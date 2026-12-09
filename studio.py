"""Arranca LangGraph Studio con el bloqueo de internet activo desde el inicio.

    python studio.py              -> abre el navegador
    python studio.py --no-browser
"""
import os
import sys

os.environ["LANGGRAPH_CLI_NO_ANALYTICS"] = "1"

from agentes import red  # noqa: E402,F401  bloquea internet en todo el servidor
from langgraph_cli.cli import cli  # noqa: E402

# --no-reload: todo en un solo proceso, así el bloqueo cubre también al servidor
sys.argv = ["langgraph", "dev", "--host", "127.0.0.1", "--port", "2024", "--no-reload", *sys.argv[1:]]
cli()
