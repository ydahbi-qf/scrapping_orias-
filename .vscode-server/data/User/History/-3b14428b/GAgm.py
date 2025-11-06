import glob
import json
import logging
import os
import shutil

import click
from pdf2image import convert_from_path
from tqdm import tqdm

from askyourguidance import settings
from helpers import llm_apis, utils

logger = logging.getLogger(__name__)


class Extractor:
    def __init__(self, prompt: str, config: dict):
        """
        Initialize the Extractor
        """
        self.prompt = prompt
        self.config = config
        self.api_config = llm_apis.OpenaiConfig(**self.config["api_config"]).to_dict()
        self.vllm_api = llm_apis.OpenaiAPI()

    def _make_prompt(self, image_path: str) -> str:
        """
        Add image to the prompt

        Args:
            image_path (str): Path to the image

        Returns:
            str: Prompt with image added
        """
        prompt = llm_apis.add_image_to_prompt(prompt=self.prompt, image_path=image_path, detail=self.config["detail"])

        return prompt

    def _call_vllm(self, path_to_image: str) -> dict:
        """
        Call LLM API to extract content from image

        Args:
            path_to_image (str): Path to the image

        Returns:
            dict: Response from the API
        """
        api_config = self.api_config.copy()
        llm_input = self._make_prompt(path_to_image)
        response = self.vllm_api.call_api(llm_input, config=api_config)
        return response

    def _parse_response(self, response: dict) -> dict:
        """
        Parse the response from the API

        Args:
            response (dict): Response from the API

        Returns:
            dict: Parsed response
        """
        try:
            content = response["content"].replace("```json\n", "").replace("```", "")
            response_dict = json.loads(content)
        except Exception as e:
            response_dict = {"error": str(e), "content": response}

        return response_dict

    def extract(self, image_path: str) -> dict:
        """
        Extract textual content from the image

        Args:
            image_path (str): Path to the image

        Returns:
            dict: Extracted content
        """
        response = self._call_vllm(image_path)
        response_dict = self._parse_response(response)
        return response_dict


@click.command()
@click.option("--pdf_path", type=click.Path(exists=True), help="Path to the PDF file.")
@click.option("--output_folder", type=click.Path(), help="Path to the output folder.")
def pdf_to_images(pdf_path, output_folder):
    """
    Convert PDF to images and save them in the output directory

    Args:
        pdf_path (str): Path to the PDF file
        output_folder (str): Output directory to save images
    """
    # Create output directory if it does not exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    # Convert PDF to images
    images = convert_from_path(pdf_path)
    for i, image in enumerate(tqdm(images)):
        image_path = os.path.join(output_folder, f"page_{i + 1}.png")
        image.save(image_path, "PNG")
        logger.info(f"Image saved at {image_path}")


def get_doc_name(png_file: str) -> str:
    """
    Get the doc name from the image filename

    Args:
        png_file (str): Path to the image file

    Returns:
        str: Doc name
    """
    return png_file.split("/")[-2]


def get_page_number(png_file: str) -> int:
    """
    Get the page number from the image filename

    Args:
        png_file (str): Path to the image file

    Returns:
        int: Page number
    """
    filename = png_file.split("/")[-1]
    page_number = int(filename.split(".")[0].split("_")[-1])
    return page_number


def images_to_llm_outputs(path_to_prompt, path_model_config_json, path_to_images, output_folder):
    """
    Given a folder of images and a prompt, extracts information (e.g. textual content, class of the image)
    from each image using the LLM API.

    Args:
        path_to_prompt (str): Path to the prompt file
        path_model_config_json (str): Path to the model config file
        path_to_images (str): Path to the images folder
        output_folder (str): Path to the output folder

    Returns:
        None
    """
    # Ensure the output folder exists
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    png_files = glob.glob(os.path.join(path_to_images, "*.png"))
    sorted_png_files = sorted(png_files, key=get_page_number)

    extractor_prompt = open(path_to_prompt).read()
    extractor_config = json.loads(open(path_model_config_json).read())
    local_extractor = Extractor(
        prompt=extractor_prompt,
        config=extractor_config,
    )

    for path_to_image in tqdm(sorted_png_files):
        response_dict = local_extractor.extract(path_to_image)

        image_filename = os.path.basename(path_to_image)
        image_filename = image_filename.split(".")[0]

        # output_file json file
        output_file_path = os.path.join(output_folder, image_filename + ".json")

        with open(output_file_path, "w") as f:
            json.dump(response_dict, f, indent=4)
        logger.info(f"LLM output saved at {output_file_path}")


def enrich_content(path_to_classes, path_to_content):
    """
    Enrich the content with additional information such as doc name, page number, and class.

    Args:
        path_to_content (str): Path to the content folder
        path_to_classes (str): Path to the classes folder

    Returns:
        None
    """
    # Ensure the output folder exists
    content_files = glob.glob(os.path.join(path_to_content, "*.json"))
    sorted_content_files = sorted(content_files, key=get_page_number)

    for path_to_image in tqdm(sorted_content_files):
        content_dict = json.load(open(path_to_image, "r"))
        doc_name = get_doc_name(path_to_image)
        page_number = get_page_number(path_to_image)

        image_class_path = os.path.join(path_to_classes, f"page_{page_number}.json")
        class_dict = json.load(open(image_class_path, "r"))

        content_dict["doc_name"] = doc_name
        content_dict["page_number"] = get_page_number(path_to_image)
        content_dict["page_class"] = class_dict["page_class"]
        for i, content_object in enumerate(content_dict["page_content"]):
            # hash of the content object which include the type and content keys
            content_object["content_id"] = utils.generate_unique_id(content_object, id_size=15)
            content_object["position_on_page"] = i

        image_filename = os.path.basename(path_to_image)
        image_filename = image_filename.split(".")[0]

        with open(path_to_image, "w") as f:
            json.dump(content_dict, f, indent=4)
        logger.info(f"Content enriched at {path_to_image}")





@click.command()
@click.option("--path_to_prompt", type=click.Path(exists=True), help="Path to the prompt file.")
@click.option("--path_model_config_json", type=click.Path(exists=True), help="Path to the model config file.")
@click.option("--path_to_images", type=click.Path(exists=True), help="Path to the images folder.")
@click.option("--path_to_classes", type=click.Path(exists=True), help="Path to the classes folder.")
@click.option("--output_folder", type=click.Path(), help="Path to the output folder.")
def extract_and_enrich_content(path_to_prompt, path_model_config_json, path_to_images, path_to_classes, output_folder):
    """
    Extract content from images and enrich the content with additional information.

    Args:
        path_to_prompt (str): Path to the prompt file
        path_model_config_json (str): Path to the model config file
        path_to_images (str): Path to the images folder
        path_to_classes (str): Path to the classes folder
        output_folder (str): Path to the output folder

    Returns:
        None
    """
    images_to_llm_outputs(path_to_prompt, path_model_config_json, path_to_images, output_folder)
    enrich_content(path_to_classes, output_folder)
