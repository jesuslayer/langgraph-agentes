"""Chat en la terminal con cualquier agente de la carpeta agentes/.

    python chat.py                       -> agente_herramientas
    python chat.py agente_simple
    python chat.py agente_equipo         -> pide un tema y ejecuta el equipo
"""
import importlib
import sys
import uuid

from langgraph.checkpoint.memory import InMemorySaver

nombre = sys.argv[1] if len(sys.argv) > 1 else "agente_herramientas"
modulo = importlib.import_module(f"agentes.{nombre}")
graph = modulo.construir(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": str(uuid.uuid4())}}

print(f"Agente: {nombre}  (escribe 'salir' para terminar)\n")

if getattr(modulo, "ENTRADA", None) == "tema":
    tema = input("Tema del video: ")
    for paso in graph.stream({"tema": tema}, config, stream_mode="updates"):
        for nodo, cambios in paso.items():
            texto = next(iter(cambios.values()), "")
            print(f"\n--- {nodo} ---\n{texto}")
    sys.exit()

while True:
    try:
        pregunta = input("Tú: ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if pregunta.lower() in {"salir", "exit", "q"}:
        break
    if not pregunta:
        continue
    for paso in graph.stream({"messages": [("user", pregunta)]}, config, stream_mode="updates"):
        for nodo, cambios in paso.items():
            msg = cambios["messages"][-1]
            if getattr(msg, "tool_calls", None):
                for tc in msg.tool_calls:
                    print(f"  [usa {tc['name']}({tc['args']})]")
            elif msg.type == "tool":
                print(f"  [resultado: {msg.content}]")
            else:
                print(f"Agente: {msg.content}\n")
