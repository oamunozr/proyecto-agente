"""Configuración del modelo a partir de variables de entorno."""

import os

from dotenv import load_dotenv


load_dotenv()


def _variable_requerida(nombre: str) -> str:
    valor = os.environ.get(nombre)
    if not valor:
        raise RuntimeError(f"Falta la variable de entorno {nombre}")
    return valor


API_KEY = _variable_requerida("LLM_API_KEY")
BASE_URL = _variable_requerida("LLM_BASE_URL")
MODELO = _variable_requerida("LLM_MODELO")
