from functools import lru_cache
from typing import Optional

import google.generativeai as genai
from google.generativeai import GenerativeModel

from ..config import GEMINI_API_KEY, GEMINI_MODEL_NAME


@lru_cache(maxsize=1)
def get_gemini_model(
    api_key: Optional[str] = None,
    model_name: Optional[str] = None,
) -> GenerativeModel:
    """
    Return a shared google-generativeai GenerativeModel instance.
    """
    resolved_api_key = api_key or GEMINI_API_KEY
    resolved_model_name = model_name or GEMINI_MODEL_NAME

    if not resolved_api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Please set the environment variable or "
            "update your configuration."
        )

    genai.configure(api_key=resolved_api_key)
    return GenerativeModel(model_name=resolved_model_name)

