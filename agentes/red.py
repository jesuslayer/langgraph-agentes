"""Guardia de red: bloquea cualquier conexión que no sea a este mismo equipo.

Se activa solo con importarlo (lo importa modelo.py, así que todos los agentes
quedan protegidos). Usa un "audit hook" de Python, que no se puede quitar y
ve todas las conexiones y búsquedas DNS, incluidas las de las librerías.

    permitir(True)   -> deja salir a internet (solo esta sesión)
    permitir(False)  -> vuelve a bloquear
"""
import ipaddress
import os
import sys

# Apaga telemetría y trazas de LangChain/LangSmith aunque haya claves puestas
for var, valor in {
    "LANGSMITH_TRACING": "false",
    "LANGCHAIN_TRACING_V2": "false",
    "LANGCHAIN_TRACING": "false",
    "LANGGRAPH_CLI_NO_ANALYTICS": "1",
    "DO_NOT_TRACK": "1",
    "HF_HUB_OFFLINE": "1",
}.items():
    os.environ[var] = valor
os.environ.pop("LANGSMITH_API_KEY", None)
os.environ.pop("LANGCHAIN_API_KEY", None)

_estado = {"permitido": os.getenv("PERMITIR_INTERNET") == "1"}
oyentes = []  # funciones a las que se avisa de cada intento bloqueado


class InternetBloqueado(ConnectionRefusedError):
    pass


def permitir(valor: bool):
    _estado["permitido"] = valor


def permitido() -> bool:
    return _estado["permitido"]


def _es_local(host) -> bool:
    if host is None or host in ("", "localhost"):
        return True
    if isinstance(host, bytes):
        host = host.decode(errors="ignore")
    try:
        return ipaddress.ip_address(str(host).split("%")[0]).is_loopback
    except ValueError:
        return False


def _bloquear(destino):
    for oyente in list(oyentes):
        try:
            oyente(destino)
        except Exception:
            pass
    raise InternetBloqueado(f"Conexión a internet bloqueada: {destino}")


def _hook(evento, args):
    if _estado["permitido"]:
        return
    if evento == "socket.getaddrinfo":
        if not _es_local(args[0]):
            _bloquear(args[0])
    elif evento in ("socket.connect", "socket.sendto"):
        direccion = args[1]
        if isinstance(direccion, tuple) and not _es_local(direccion[0]):
            _bloquear(direccion[0])


if not getattr(sys, "_guardia_red_activa", False):
    sys.addaudithook(_hook)
    sys._guardia_red_activa = True
