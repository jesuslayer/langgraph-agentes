"""Herramientas (tools) que los agentes pueden usar.

Para crear una nueva: escribe una función con @tool, un docstring claro
(el modelo lo lee para decidir cuándo usarla) y añádela a TODAS.
"""
import ast
import operator
from datetime import datetime

from langchain_core.tools import tool

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv, ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def _evaluar(nodo):
    # Evaluador seguro: solo números y operadores, nunca eval()
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
        return nodo.value
    if isinstance(nodo, ast.BinOp) and type(nodo.op) in _OPS:
        return _OPS[type(nodo.op)](_evaluar(nodo.left), _evaluar(nodo.right))
    if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in _OPS:
        return _OPS[type(nodo.op)](_evaluar(nodo.operand))
    raise ValueError("Expresión no permitida")


@tool
def calculadora(expresion: str) -> str:
    """Calcula una expresión matemática, por ejemplo '(3.5 * 2) ** 2 / 7'."""
    try:
        return str(_evaluar(ast.parse(expresion, mode="eval").body))
    except Exception as e:
        return f"Error: {e}"


@tool
def fecha_hora() -> str:
    """Devuelve la fecha y hora actuales del equipo."""
    return datetime.now().strftime("%A %d/%m/%Y %H:%M")


@tool
def convertir_unidades(valor: float, de: str, a: str) -> str:
    """Convierte longitudes y masas. Unidades: mm, cm, m, km, in, ft, g, kg, lb."""
    factores = {
        "mm": ("l", 0.001), "cm": ("l", 0.01), "m": ("l", 1), "km": ("l", 1000),
        "in": ("l", 0.0254), "ft": ("l", 0.3048),
        "g": ("m", 0.001), "kg": ("m", 1), "lb": ("m", 0.45359237),
    }
    if de not in factores or a not in factores or factores[de][0] != factores[a][0]:
        return "Unidades no compatibles"
    return f"{valor * factores[de][1] / factores[a][1]:.6g} {a}"


TODAS = [calculadora, fecha_hora, convertir_unidades]
