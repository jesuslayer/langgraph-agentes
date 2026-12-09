"""Elige el LLM que usan todos los agentes, según el archivo .env.

PROVEEDOR=lmstudio  -> modelo local de LM Studio (gratis, sin internet)
PROVEEDOR=anthropic -> Claude por API (necesita ANTHROPIC_API_KEY)
"""
import json
import os
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from agentes import red  # noqa: E402,F401  activa el bloqueo de internet


def _primer_modelo_cargado(base_url: str) -> str:
    """Si no se indicó modelo, usa el primero que LM Studio tenga cargado."""
    try:
        with urllib.request.urlopen(f"{base_url}/models", timeout=5) as r:
            datos = json.load(r)["data"]
    except OSError as e:
        raise RuntimeError(
            "No se pudo conectar con LM Studio. Abre LM Studio, carga un modelo "
            "y arranca el servidor (o ejecuta 'Iniciar LM Studio.bat')."
        ) from e
    llms = [m["id"] for m in datos if "embed" not in m["id"]]
    if not llms:
        raise RuntimeError("LM Studio está encendido pero no tiene ningún modelo cargado.")
    return llms[0]


def get_llm(temperature: float = 0.3):
    proveedor = os.getenv("PROVEEDOR", "lmstudio").lower()

    if proveedor == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
            temperature=temperature,
        )

    from langchain_openai import ChatOpenAI

    base_url = os.getenv("LMSTUDIO_URL", "http://localhost:1234/v1")
    modelo = os.getenv("LMSTUDIO_MODEL") or _primer_modelo_cargado(base_url)
    return ChatOpenAI(
        model=modelo,
        base_url=base_url,
        api_key="lm-studio",  # LM Studio no valida la clave
        temperature=temperature,
    )
