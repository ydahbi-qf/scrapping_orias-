"""
For now this api simply gets pdf files and returns a dictionary containing filename and fulltext (not cleaned).

TODO:
1. Adapt to input format (TBD)
2. Adapt output format (TBD)
3. Test different OCR tools to find top-3
4. Configure file with OCR tools etc
5. Docker
6. Pre-commit (Pierre)
"""

import os
import time
import json
import logging
from typing import Union
from io import BytesIO
from tempfile import TemporaryDirectory

import requests
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from pydantic import BaseModel, HttpUrl

from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import DocumentStream

from extractors_llm.extract_pdf_info import Extractor, pdf_to_images, images_to_llm_outputs


app = FastAPI()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
# Logger général (console uniquement)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Logger temps total -> fichier à la racine
timing_log_path = os.path.join(os.path.dirname(__file__), "ocr_timing.log")
timing_logger = logging.getLogger("timing_logger")
timing_logger.setLevel(logging.INFO)
timing_handler = logging.FileHandler(timing_log_path, encoding="utf-8")
timing_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
timing_logger.addHandler(timing_handler)
timing_logger.propagate = False

@app.get("/")
async def root():
    """Root endpoint for health checks."""
    return {"status": "ok", "service": "OCR Microservice"}


# Define request model for file URL input
class FileRequest(BaseModel):
    """
    Request model for file conversion.
    
    Attributes:
        url (HttpUrl): The URL of the document to be processed.
                      Must be a valid HTTP/HTTPS URL.
    """
    url: HttpUrl


# Initialize document converter
converter = DocumentConverter()


@app.post("/ocr/")
async def ocr_file(
    file: UploadFile = File(None),
    url: str = Form(None)
) -> Union[str, None]:
    """
    Process a document either from a file upload or a URL and return its text content.
    
    This endpoint accepts either a file upload or a URL pointing to a document,
    processes it using the document converter, and returns the extracted text
    in markdown format.
    
    Args:
        file (UploadFile, optional): The uploaded file to process.
        url (str, optional): The URL of the document to process.
        
    Returns:
        Union[str, None]: The extracted text in markdown format,
                         or None if processing fails.
        
    Raises:
        HTTPException: If there's an error processing the document or if neither file nor url is provided.
    """
    logger.info(f"Received request - file: {file is not None}, url: {url}")
    
    if not file and not url:
        raise HTTPException(status_code=400, detail="Either file or url must be provided")
    
    try:
        if file:
            logger.info("Telechargment du fichier")
            # Process uploaded file
            content = await file.read()
            document_stream = DocumentStream(
                name=file.filename,
                stream=BytesIO(content)
            )
            logger.info("fin du telechargement")
        else:
            # Process URL
            response = requests.get(url)
            response.raise_for_status()
            document_stream = DocumentStream(
                name="downloaded_file",
                stream=BytesIO(response.content)
            )

        # Convert the document
        result = converter.convert(document_stream)
        logger.info("converssson du fichier")
        return result.document.export_to_markdown()
        
    except requests.RequestException as e:
        logger.error(f"Failed to process document: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to process document: {str(e)}")
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")



import os
import time
import logging
from typing import Union
from io import BytesIO
from tempfile import TemporaryDirectory

import requests
from fastapi import FastAPI, File, UploadFile, HTTPException, Form

from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import DocumentStream

from extractors_llm.extract_pdf_info import pdf_to_images, images_to_llm_outputs

app = FastAPI()

# Logger général (console uniquement)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Logger temps total -> fichier à la racine
timing_log_path = os.path.join(os.path.dirname(__file__), "ocr_timing.log")
timing_logger = logging.getLogger("timing_logger")
timing_logger.setLevel(logging.INFO)
timing_handler = logging.FileHandler(timing_log_path, encoding="utf-8")
timing_handler.setFormatter(logging.Formatter('%(asctime)s [%(levelname)s] %(message)s'))
timing_logger.addHandler(timing_handler)
timing_logger.propagate = False

@app.post("/ocr_with_llm/")
async def extract_pdf_with_llm(
    file: UploadFile = File(None),
    url: str = Form(None)
) -> Union[str, None]:
    logger.info(f"Received extractor request - file: {file is not None}, url: {url}")
    start_time = time.time()

    if not file and not url:
        raise HTTPException(status_code=400, detail="Un fichier ou une URL doit être fourni.")

    try:
        # Récupérer le contenu PDF
        if file:
            content = await file.read()
            filename = file.filename
        else:
            response = requests.get(url)
            response.raise_for_status()
            content = response.content
            filename = "from_url.pdf"

        with TemporaryDirectory() as tmpdir:
            temp_pdf_path = os.path.join(tmpdir, filename)
            with open(temp_pdf_path, "wb") as f:
                f.write(content)

            images_dir = os.path.join(tmpdir, "images")
            output_dir = os.path.join(tmpdir, "markdown")
            prompt_path = os.path.join("extractors_llm", "prompt.txt")
            config_path = os.path.join("extractors_llm", "config.json")

            pdf_to_images(temp_pdf_path, images_dir)

            images_to_llm_outputs(
                path_to_prompt=prompt_path,
                path_model_config_json=config_path,
                path_to_images=images_dir,
                output_folder=output_dir,
                merge_output=True
            )

            full_output_path = os.path.join(output_dir, "full_output.md")
            total_time = time.time() - start_time
            timing_logger.info(
                f"Temps total de traitement /ocr_with_llm/ : {total_time:.2f} sec | Fichier : {filename}"
            )

            if os.path.exists(full_output_path):
                with open(full_output_path, "r", encoding="utf-8") as f:
                    return f.read()

            return None

    except requests.RequestException as e:
        logger.error(f"Erreur de téléchargement du fichier depuis l'URL : {str(e)}")
        raise HTTPException(status_code=400, detail="Erreur lors du téléchargement du fichier PDF.")
    except Exception as e:
        logger.error(f"Erreur lors de l'extraction LLM : {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur : {str(e)}")
