"""Helpers for extracting JSON objects from model responses."""

import json
from typing import Any


def load_first_json_object(raw_content: str) -> dict[str, Any]:
    """Load the first JSON object, allowing prose or Markdown fences around it."""
    try:
        value = json.loads(raw_content)
    except json.JSONDecodeError:
        start = raw_content.find("{")
        if start < 0:
            raise
        value, _ = json.JSONDecoder().raw_decode(raw_content[start:])

    if not isinstance(value, dict):
        raise ValueError("Response must contain a JSON object")
    return value
