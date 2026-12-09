"""App de escritorio para usar y ver los agentes. 100 % local.

Se abre con el acceso directo "Agentes LangGraph" del escritorio.
"""
import importlib
import queue
import subprocess
import threading
import tkinter as tk
import traceback
import uuid
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk

CARPETA = Path(__file__).resolve().parent
NO_AGENTES = {"__init__", "modelo", "herramientas", "red"}
LMS = Path.home() / ".lmstudio" / "bin" / "lms.exe"

from agentes import red  # activa el bloqueo antes de cargar nada más  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402


class App:
    def __init__(self, raiz: tk.Tk):
        self.raiz = raiz
        self.cola = queue.Queue()
        self.graph = None
        self.modulo = None
        self.ocupado = False
        red.oyentes.append(lambda destino: self.cola.put(("bloqueo", destino)))

        raiz.title("Agentes LangGraph (local)")
        raiz.geometry("1100x700")
        raiz.minsize(800, 500)

        barra = ttk.Frame(raiz, padding=6)
        barra.pack(fill="x")
        ttk.Label(barra, text="Agente:").pack(side="left")
        self.combo = ttk.Combobox(barra, state="readonly", width=28, values=self._listar_agentes())
        self.combo.pack(side="left", padx=4)
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.cargar_agente())
        ttk.Button(barra, text="Nueva conversación", command=self.nueva_conversacion).pack(side="left", padx=4)
        ttk.Button(barra, text="Recargar agentes", command=self.recargar).pack(side="left", padx=4)
        ttk.Button(barra, text="Iniciar LM Studio", command=self.iniciar_lmstudio).pack(side="left", padx=4)
        ttk.Button(barra, text="Abrir LangGraph Studio", command=self.abrir_studio).pack(side="left", padx=4)
        self.boton_red = ttk.Button(barra, command=self.alternar_internet)
        self.boton_red.pack(side="right")
        self.etiqueta_red = tk.Label(barra, font=("Segoe UI", 10, "bold"))
        self.etiqueta_red.pack(side="right", padx=8)

        panel = ttk.PanedWindow(raiz, orient="horizontal")
        panel.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        izq = ttk.Frame(panel)
        self.chat = scrolledtext.ScrolledText(izq, wrap="word", font=("Segoe UI", 11), state="disabled")
        self.chat.pack(fill="both", expand=True)
        for etiqueta, color in {"tu": "#1f6feb", "agente": "#1a7f37", "tool": "#8250df",
                                "sistema": "#6e7781", "error": "#cf222e"}.items():
            self.chat.tag_config(etiqueta, foreground=color)
        self.chat.tag_config("tu", font=("Segoe UI", 11, "bold"))

        entrada = ttk.Frame(izq)
        entrada.pack(fill="x", pady=(6, 0))
        self.texto = ttk.Entry(entrada, font=("Segoe UI", 11))
        self.texto.pack(side="left", fill="x", expand=True)
        self.texto.bind("<Return>", lambda e: self.enviar())
        self.boton_enviar = ttk.Button(entrada, text="Enviar", command=self.enviar)
        self.boton_enviar.pack(side="left", padx=(6, 0))
        panel.add(izq, weight=3)

        der = ttk.Frame(panel)
        ttk.Label(der, text="Grafo del agente", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.lienzo = tk.Canvas(der, bg="white", highlightthickness=1, highlightbackground="#d0d7de")
        self.lienzo.pack(fill="both", expand=True)
        self.lienzo.bind("<Configure>", lambda e: self.dibujar_grafo())
        panel.add(der, weight=2)

        self.estado = ttk.Label(raiz, anchor="w", padding=(6, 2))
        self.estado.pack(fill="x")

        self._pintar_red()
        if "agente_herramientas" in self.combo["values"]:
            self.combo.set("agente_herramientas")
        elif self.combo["values"]:
            self.combo.current(0)
        self.cargar_agente()
        self.raiz.after(100, self._procesar_cola)

    # ---------- agentes ----------
    def _listar_agentes(self):
        return sorted(p.stem for p in (CARPETA / "agentes").glob("*.py") if p.stem not in NO_AGENTES)

    def recargar(self):
        self.combo["values"] = self._listar_agentes()
        self.cargar_agente(forzar=True)

    def cargar_agente(self, forzar=False):
        nombre = self.combo.get()
        if not nombre:
            return
        try:
            modulo = importlib.import_module(f"agentes.{nombre}")
            if forzar:
                modulo = importlib.reload(modulo)
            self.modulo = modulo
            self.graph = modulo.construir(checkpointer=InMemorySaver())
            self.nueva_conversacion()
            modelo = getattr(getattr(modulo, "llm", None), "model_name", None) or "?"
            self.estado.config(text=f"Agente '{nombre}' listo · modelo: {modelo}")
        except Exception as e:
            self.graph = None
            self.escribir(f"No se pudo cargar '{nombre}': {e}\n", "error")
            self.estado.config(text="Error al cargar el agente")
        self.dibujar_grafo()

    def nueva_conversacion(self):
        self.config = {"configurable": {"thread_id": str(uuid.uuid4())}}
        self.chat.config(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.config(state="disabled")
        if self.modulo is not None and getattr(self.modulo, "ENTRADA", None) == "tema":
            self.escribir("Escribe un tema y el equipo de agentes trabajará en él.\n\n", "sistema")

    # ---------- chat ----------
    def escribir(self, texto, etiqueta=None):
        self.chat.config(state="normal")
        self.chat.insert("end", texto, etiqueta)
        self.chat.see("end")
        self.chat.config(state="disabled")

    def enviar(self):
        pregunta = self.texto.get().strip()
        if not pregunta or self.ocupado or self.graph is None:
            return
        self.texto.delete(0, "end")
        self.escribir(f"Tú: {pregunta}\n", "tu")
        self.ocupado = True
        self.boton_enviar.config(state="disabled")
        self.estado.config(text="Pensando...")
        threading.Thread(target=self._ejecutar, args=(pregunta,), daemon=True).start()

    def _ejecutar(self, pregunta):
        try:
            if getattr(self.modulo, "ENTRADA", None) == "tema":
                entrada = {"tema": pregunta}
            else:
                entrada = {"messages": [("user", pregunta)]}
            for paso in self.graph.stream(entrada, self.config, stream_mode="updates"):
                for nodo, cambios in paso.items():
                    self.cola.put(("paso", nodo, cambios))
        except Exception as e:
            self.cola.put(("error", f"{type(e).__name__}: {e}", traceback.format_exc()))
        self.cola.put(("fin",))

    def _mostrar_paso(self, nodo, cambios):
        self.dibujar_grafo(activo=nodo)
        if not cambios:
            return
        if "messages" not in cambios:
            for clave, valor in cambios.items():
                if isinstance(valor, str):
                    self.escribir(f"[{nodo} · {clave}]\n", "tool")
                    self.escribir(f"{valor}\n\n")
            return
        msg = cambios["messages"][-1]
        if getattr(msg, "tool_calls", None):
            for tc in msg.tool_calls:
                self.escribir(f"   ⚙ usa {tc['name']}({tc['args']})\n", "tool")
        elif msg.type == "tool":
            self.escribir(f"   ↳ {msg.content}\n", "tool")
        else:
            self.escribir("Agente: ", "agente")
            self.escribir(f"{msg.content}\n\n")

    def _procesar_cola(self):
        try:
            while True:
                item = self.cola.get_nowait()
                tipo = item[0]
                if tipo == "paso":
                    self._mostrar_paso(item[1], item[2])
                elif tipo == "bloqueo":
                    self.escribir(f"🔒 Bloqueado intento de conexión a internet: {item[1]}\n", "error")
                elif tipo == "error":
                    self.escribir(f"Error: {item[1]}\n", "error")
                    if "Connection" in item[1] or "LM Studio" in item[1]:
                        self.escribir("¿Está LM Studio encendido? Pulsa 'Iniciar LM Studio'.\n", "sistema")
                elif tipo == "fin":
                    self.ocupado = False
                    self.boton_enviar.config(state="normal")
                    self.estado.config(text="Listo")
                    self.dibujar_grafo()
                elif tipo == "info":
                    self.escribir(item[1], "sistema")
        except queue.Empty:
            pass
        self.raiz.after(100, self._procesar_cola)

    # ---------- LM Studio ----------
    def iniciar_lmstudio(self):
        if not LMS.exists():
            messagebox.showerror("LM Studio", f"No encuentro {LMS}")
            return

        def tarea():
            self.cola.put(("info", "Iniciando LM Studio y cargando qwen/qwen3.5-9b...\n"))
            sin_ventana = subprocess.CREATE_NO_WINDOW
            subprocess.run([str(LMS), "server", "start"], creationflags=sin_ventana, capture_output=True)
            r = subprocess.run([str(LMS), "load", "qwen/qwen3.5-9b", "--yes"],
                               creationflags=sin_ventana, capture_output=True, text=True)
            ok = r.returncode == 0
            self.cola.put(("info", "LM Studio listo. Pulsa 'Recargar agentes'.\n\n" if ok
                           else f"LM Studio falló: {r.stderr[-300:]}\n"))

        threading.Thread(target=tarea, daemon=True).start()

    # ---------- LangGraph Studio ----------
    def abrir_studio(self):
        if not messagebox.askyesno(
            "¿Abrir LangGraph Studio?",
            "Qué pasa si dices Sí:\n\n"
            "•  Se abre una página web (smith.langchain.com)\n"
            "•  Te pide una cuenta gratis de LangChain\n"
            "•  Tus agentes y conversaciones SE QUEDAN en tu PC\n"
            "•  Los datos de uso están APAGADOS\n"
            "•  El bloqueo de internet sigue ACTIVO\n\n"
            "Se abrirá una ventana negra. Para cerrar Studio, cierra esa ventana.",
        ):
            return
        subprocess.Popen([str(CARPETA / "python" / "python.exe"), str(CARPETA / "studio.py")],
                         cwd=CARPETA, creationflags=subprocess.CREATE_NEW_CONSOLE)
        self.escribir("Abriendo LangGraph Studio en el navegador (tarda unos segundos)...\n\n", "sistema")

    # ---------- internet ----------
    def _pintar_red(self):
        if red.permitido():
            self.etiqueta_red.config(text="🌐 INTERNET PERMITIDO", fg="#cf222e")
            self.boton_red.config(text="Bloquear internet")
        else:
            self.etiqueta_red.config(text="🔒 Sin internet (solo local)", fg="#1a7f37")
            self.boton_red.config(text="Permitir internet…")

    def alternar_internet(self):
        if red.permitido():
            red.permitir(False)
        elif messagebox.askyesno(
            "Permitir internet",
            "¿Permitir que los agentes se conecten a internet durante esta sesión?\n\n"
            "Solo hace falta para usar Claude por API (PROVEEDOR=anthropic) o herramientas web.\n"
            "Si activaste el bloqueo del Firewall, también tendrás que quitarlo.",
            icon="warning",
        ):
            red.permitir(True)
        self._pintar_red()

    # ---------- grafo ----------
    def dibujar_grafo(self, activo=None):
        c = self.lienzo
        c.delete("all")
        if self.graph is None:
            return
        g = self.graph.get_graph()
        orden, vistos, cola = [], set(), ["__start__"]
        while cola:
            n = cola.pop(0)
            if n in vistos or n not in g.nodes:
                continue
            vistos.add(n)
            orden.append(n)
            cola += [e.target for e in g.edges if e.source == n and e.target != "__end__"]
        orden += [n for n in g.nodes if n not in vistos and n != "__end__"]
        if "__end__" in g.nodes:
            orden.append("__end__")

        ancho = max(c.winfo_width(), 200)
        alto = max(c.winfo_height(), 200)
        paso = min(90, (alto - 40) / max(len(orden), 1))
        pos = {n: (ancho / 2 - 40, 30 + i * paso) for i, n in enumerate(orden)}

        for e in g.edges:
            if e.source not in pos or e.target not in pos:
                continue
            (x1, y1), (x2, y2) = pos[e.source], pos[e.target]
            guion = (4, 3) if e.conditional else None
            if y2 > y1:
                c.create_line(x1, y1 + 16, x2, y2 - 16, arrow="last", dash=guion, fill="#57606a", width=1.5)
            else:  # arista de vuelta: curva por la derecha
                xr = x1 + 110 + 15 * abs(orden.index(e.source) - orden.index(e.target))
                c.create_line(x1 + 60, y1, xr, y1, xr, y2, x2 + 60, y2, smooth=True,
                              arrow="last", dash=guion, fill="#8250df", width=1.5)

        for n, (x, y) in pos.items():
            inicio_fin = n in ("__start__", "__end__")
            relleno = "#ffd33d" if n == activo else ("#eaeef2" if inicio_fin else "#ddf4ff")
            c.create_rectangle(x - 60, y - 16, x + 60, y + 16, fill=relleno, outline="#0969da",
                               width=2 if n == activo else 1)
            texto = {"__start__": "INICIO", "__end__": "FIN"}.get(n, n)
            c.create_text(x, y, text=texto, font=("Segoe UI", 9, "bold" if not inicio_fin else "normal"))
        c.create_text(8, alto - 10, anchor="w", fill="#6e7781", font=("Segoe UI", 8),
                      text="línea discontinua = decisión del agente · amarillo = paso actual")


if __name__ == "__main__":
    raiz = tk.Tk()
    App(raiz)
    raiz.mainloop()
