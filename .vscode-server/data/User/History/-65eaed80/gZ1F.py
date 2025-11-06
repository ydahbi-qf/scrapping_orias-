import json
import os
from openai import OpenAI
from PIL import Image

class Extractor:
    def __init__(self, prompt: str, config: dict):
        self.prompt = prompt
        self.api_key = config["api_config"]["api_key"]
        self.model = config["api_config"]["model"]
        self.temperature = config["api_config"].get("temperature", 0.2)
        self.max_tokens = config["api_config"].get("max_tokens", 1000)

    def _make_prompt(self, image_path: str):
        # GPT-4o vision : pas besoin d'intégrer l'image dans le prompt
        return self.prompt

    def extract(self, image_path: str):
        from openai import OpenAI
        import base64

        client = OpenAI(api_key=self.api_key)

        with open(image_path, "rb") as img_file:
            b64_image = base64.b64encode(img_file.read()).decode("utf-8")

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "user", "content": [
                    {"type": "text", "text": self.prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64_image}"}}
                ]}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )

        try:
            content = response.choices[0].message.content
            if content.startswith("```json"):
                content = content.replace("```json", "").replace("```", "").strip()
            return json.loads(content)
        except Exception as e:
            return {"error": str(e), "content": response.choices[0].message.content}
