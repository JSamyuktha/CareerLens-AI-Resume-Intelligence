import json
from typing import Any

class GeminiClient:
    def __init__(self, api_key: str = "", model: str = "gemini-2.0-flash"):
        self.api_key = api_key
        self.model = model
        self._client = None
        if api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=api_key)
            except Exception:
                self._client = None

    def generate_json(self, prompt: str, schema: dict[str, Any] | None = None) -> dict[str, Any] | None:
        if not self._client:
            return None
        try:
            response = self._client.models.generate_content(
                model=self.model,
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            return json.loads(response.text)
        except Exception:
            return None
