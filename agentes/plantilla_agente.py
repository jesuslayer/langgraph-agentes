"""PLANTILLA: copia este archivo para crear tu propio agente.

1. Copia y renombra (ej. agentes/mi_agente.py).
2. Cambia SISTEMA y, si quieres, las herramientas.
3. Añádelo a langgraph.json para verlo en LangGraph Studio.
4. Pruébalo: chat.bat mi_agente
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agentes.herramientas import TODAS
from agentes.modelo import get_llm

SISTEMA = SystemMessage("Describe aquí el rol y las reglas de tu agente.")
HERRAMIENTAS = TODAS  # o una lista propia, ej. [calculadora]

llm = get_llm().bind_tools(HERRAMIENTAS)


def agente(state: MessagesState):
    return {"messages": [llm.invoke([SISTEMA, *state["messages"]])]}


def construir(checkpointer=None):
    g = StateGraph(MessagesState)
    g.add_node("agente", agente)
    g.add_node("tools", ToolNode(HERRAMIENTAS))
    g.add_edge(START, "agente")
    g.add_conditional_edges("agente", tools_condition)
    g.add_edge("tools", "agente")
    return g.compile(checkpointer=checkpointer)


graph = construir()
