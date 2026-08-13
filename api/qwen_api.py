import base64
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class QwenAPI:

    def __init__(self):

        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL"),
        )

        self.model = os.getenv("MODEL_NAME")

    def _encode_image(self, image_path: Path):

        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    def _extract_json(self, text):

        text = text.strip()

        if text.startswith("```"):

            lines = text.splitlines()

            if lines[0].startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]

            text = "\n".join(lines)

        return text.strip()

    def inference(
        self,
        image_path,
        prompt,
        temperature=0,
        top_p=1,
        max_tokens=8192,
    ):

        image_base64 = self._encode_image(image_path)

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt,
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            },
                        },
                    ],
                }
            ],
        )

        content = self._extract_json(
            response.choices[0].message.content
        )

        result = json.loads(content)

        return {
            "result": result,
            "usage": response.usage.model_dump(),
            "model": response.model,
        }