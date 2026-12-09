"""Ejemplo 3: varios agentes en cadena (investigador -> escritor -> revisor).

Cada nodo es un "agente" con su propio rol. El revisor puede devolver
el texto al escritor hasta 2 veces si no lo aprueba.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from agentes.modelo import get_llm

llm = get_llm(temperature=0.5)

# La app y chat.py envían el texto del usuario como "tema" en vez de como mensaje
ENTRADA = "tema"


class Estado(TypedDict, total=False):
    tema: str
    notas: str
    borrador: str
    revision: str
    intentos: int


def investigador(s: Estado):
    r = llm.invoke(f"Lista 5 ideas clave y datos concretos sobre: {s['tema']}. Solo viñetas.")
    return {"notas": r.content, "intentos": 0}


def escritor(s: Estado):
    extra = f"\nCorrige según esta revisión:\n{s['revision']}" if s.get("revision") else ""
    r = llm.invoke(
        f"Escribe un guion corto (máx. 120 palabras) para un video sobre '{s['tema']}' "
        f"usando estas notas:\n{s['notas']}{extra}"
    )
    return {"borrador": r.content, "intentos": s.get("intentos", 0) + 1}


def revisor(s: Estado):
    r = llm.invoke(
        "Revisa este guion. Si está bien responde solo 'APROBADO'. "
        f"Si no, da 2 correcciones concretas.\n\n{s['borrador']}"
    )
    return {"revision": r.content}


def decidir(s: Estado):
    if "APROBADO" in s["revision"].upper() or s["intentos"] >= 2:
        return END
    return "escritor"


def construir(checkpointer=None):
    g = StateGraph(Estado)
    g.add_node("investigador", investigador)
    g.add_node("escritor", escritor)
    g.add_node("revisor", revisor)
    g.add_edge(START, "investigador")
    g.add_edge("investigador", "escritor")
    g.add_edge("escritor", "revisor")
    g.add_conditional_edges("revisor", decidir, ["escritor", END])
    return g.compile(checkpointer=checkpointer)


graph = construir()
