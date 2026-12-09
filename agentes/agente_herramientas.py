"""Ejemplo 2: agente ReAct que decide cuándo usar herramientas.

    START -> agente --(pide herramienta)--> herramientas -> agente ...
                    +--(responde)--> END
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agentes.herramientas import TODAS
from agentes.modelo import get_llm

SISTEMA = SystemMessage(
    "Eres un asistente en español. Usa las herramientas cuando necesites "
    "calcular, convertir unidades o saber la fecha. Responde breve."
)

llm = get_llm().bind_tools(TODAS)


def agente(state: MessagesState):
    return {"messages": [llm.invoke([SISTEMA, *state["messages"]])]}


def construir(checkpointer=None):
    g = StateGraph(MessagesState)
    g.add_node("agente", agente)
    g.add_node("herramientas", ToolNode(TODAS))
    g.add_edge(START, "agente")
    # tools_condition: si el modelo pidió una herramienta va a "tools", si no, termina
    g.add_conditional_edges("agente", tools_condition, {"tools": "herramientas", "__end__": "__end__"})
    g.add_edge("herramientas", "agente")
    return g.compile(checkpointer=checkpointer)


graph = construir()
