from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv
import streamlit as st


load_dotenv()


def _get_setting(name: str, default: str = "") -> str:
    env_value = os.getenv(name)
    if env_value is not None and env_value != "":
        return env_value

    try:
        secret_value = st.secrets.get(name)
        if secret_value is not None:
            return str(secret_value)
    except Exception:
        pass

    return default


@dataclass(frozen=True)
class Settings:
    api_key: str
    base_url: str
    model: str
    default_output_language: str
    max_input_chars: int



def get_settings() -> Settings:
    return Settings(
        api_key=_get_setting("GENAI_API_KEY", ""),
        base_url=_get_setting("GENAI_BASE_URL", "https://api.openai.com/v1"),
        model=_get_setting("GENAI_MODEL", "gpt-4.1-mini"),
        default_output_language=_get_setting("DEFAULT_OUTPUT_LANGUAGE", "Vietnamese"),
        max_input_chars=int(_get_setting("MAX_INPUT_CHARS", "50000")),
    )
