"""Optional vision-language model client for final layout review."""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from typing import List, Optional


class VisionClientError(Exception):
    pass


class OpenAIVisionClient:
    """OpenAI-compatible vision client."""

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: str = "gpt-4o-mini"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY") or os.getenv("KIMI_API_KEY")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL") or os.getenv("KIMI_BASE_URL")
        self.model = model
        if not self.api_key:
            raise VisionClientError("No API key provided; set OPENAI_API_KEY or HarnessConfig.vision.api_key.")

    def review_images(self, image_paths: List[Path], prompt: str) -> List[dict]:
        try:
            import openai
        except ImportError as exc:
            raise VisionClientError("openai package is required for vision review") from exc

        client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)

        content = [{"type": "text", "text": prompt}]
        for path in image_paths:
            data = base64.b64encode(path.read_bytes()).decode("utf-8")
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{data}"},
            })

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": content}],
                response_format={"type": "json_object"},
                max_tokens=1024,
            )
            text = response.choices[0].message.content or "[]"
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                # Accept either a top-level list or {"issues": [...]}
                return parsed.get("issues", []) if "issues" in parsed else [parsed]
            if isinstance(parsed, list):
                return parsed
            return []
        except Exception as exc:
            raise VisionClientError(f"Vision API request failed: {exc}") from exc
