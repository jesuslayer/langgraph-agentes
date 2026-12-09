"""Ejemplo 1: chatbot con memoria. El grafo más pequeño posible.

    START -> chatbot -> END
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langgraph.graph import END, START, MessagesState, StateGraph

from agentes.modelo import get_llm

llm = get_llm()


def chatbot(state: MessagesState):
    return {"messages": [llm.invoke(state["messages"])]}


def construir(checkpointer=None):
    g = StateGraph(MessagesState)
    g.add_node("chatbot", chatbot)
    g.add_edge(START, "chatbot")
    g.add_edge("chatbot", END)
    return g.compile(checkpointer=checkpointer)


# LangGraph Studio carga esta variable (ver langgraph.json)
graph = construir()
