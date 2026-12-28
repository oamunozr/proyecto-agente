"""Configuración del modelo a partir de variables de entorno."""

import os

from agents import (
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
    set_tracing_export_api_key,
)
from dotenv import load_dotenv
from openai import AsyncOpenAI


load_dotenv()

API_KEY = os.getenv("LLM_API_KEY", "")
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
MODELO = os.getenv("LLM_MODELO", "gpt-5.6-luna")
ES_OPENAI = "api.openai.com" in BASE_URL

if ES_OPENAI and API_KEY:
    set_tracing_export_api_key(API_KEY)
else:
    set_tracing_disabled(True)


def modelo() -> OpenAIChatCompletionsModel:
    if not API_KEY:
        raise RuntimeError(
            "Falta LLM_API_KEY: copia .env.example como .env y pon tu clave."
        )

    return OpenAIChatCompletionsModel(
        model=MODELO,
        openai_client=AsyncOpenAI(api_key=API_KEY, base_url=BASE_URL),
    )
