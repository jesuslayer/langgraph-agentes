[English](README.md) | **Español**

# Agentes LangGraph (locales)

Pequeño kit para probar agentes de IA hechos con LangGraph que usan un modelo local de LM Studio, con una app de ventana, chat en consola y un bloqueo de internet activado por defecto.

## ¿Quién puede usarlo?

Cualquiera con **Windows** y **LM Studio** instalado con un modelo descargado (se recomienda `qwen/qwen3.5-9b`), y un equipo capaz de ejecutar ese modelo. Funciona sin internet una vez instalado todo. Nivel: **Básico** para usarlo; **Intermedio** para la instalación inicial, porque hay que preparar la carpeta `python` (ver Instalación).

## Requisitos

- Windows (los lanzadores son `.bat` y `.ps1`; el código usa `CREATE_NO_WINDOW`, propio de Windows).
- [LM Studio](https://lmstudio.ai) con un modelo descargado. El script `Iniciar LM Studio.bat` carga `qwen/qwen3.5-9b` (y deja comentada la línea para `qwen/qwen3.5-35b-a3b`, para agentes grandes).
- Python. La documentación del proyecto habla de un Python 3.13 propio; otras versiones no se han verificado.
- Las librerías de `requirements.txt` (versiones fijadas; incluye `langgraph`, `langchain-openai`, `langchain-anthropic`, `langgraph-cli`, etc.).
- Opcional: una clave de API de Anthropic, solo si quieres usar Claude en vez del modelo local (cuesta dinero y necesita internet).

## Instalación

Los `.bat` y la app esperan un Python **dentro de una carpeta llamada `python` junto a los archivos**, es decir, `python\python.exe` (y `python\pythonw.exe` para el firewall). Esa carpeta no está en el repositorio. Dos formas de resolverlo:

### Opción A: crear la carpeta `python` (no hay que cambiar nada)

1. Instala Python 3.13 con el instalador de python.org. En "Customize installation", elige como carpeta de destino una carpeta llamada `python` dentro de este proyecto (no hace falta añadirlo al PATH). Debe incluir tcl/tk, que la app de ventana necesita.
2. Abre una consola en la carpeta del proyecto e instala las librerías:
   `python\python.exe -m pip install -r requirements.txt`
3. Instala LM Studio y descarga el modelo `qwen/qwen3.5-9b`.

### Opción B: usar un entorno virtual

1. `python -m venv .venv` y luego `.venv\Scripts\python.exe -m pip install -r requirements.txt`
2. Cambia `python\python.exe` por `.venv\Scripts\python.exe` en estos archivos: `chat.bat`, `Abrir LangGraph Studio.bat`, y la línea `subprocess.Popen([str(CARPETA / "python" / "python.exe"), ...` de `app_escritorio.pyw`. En los `.ps1` de Firewall, la línea `$programas = @("$carpeta\python\python.exe", ...)`.

## Uso

1. Abre LM Studio y carga un modelo, o ejecuta `Iniciar LM Studio.bat` (arranca el servidor y carga `qwen/qwen3.5-9b`; requiere que `lms.exe` esté en `%USERPROFILE%\.lmstudio\bin\`).
2. Abre la app de ventana. No hay acceso directo en el repositorio; la forma natural es ejecutar `app_escritorio.pyw` con el Python de la carpeta (por ejemplo `python\pythonw.exe app_escritorio.pyw`; este comando no está probado por mí, es lo que se deduce de los archivos).
3. Elige un agente en el menú de arriba y escribe abajo. A la derecha se ve el grafo del agente.
4. Alternativa en consola: doble clic en `chat.bat` (usa `agente_herramientas`), o desde una consola `chat.bat agente_simple`.

Agentes incluidos (carpeta `agentes/`):

| Archivo | Qué hace |
|---|---|
| `agente_simple.py` | Chatbot con memoria. |
| `agente_herramientas.py` | Decide cuándo usar herramientas: calculadora, unidades, fecha. |
| `agente_equipo.py` | Tres agentes en cadena (investigador, escritor, revisor); le das un tema para un guion de video. |
| `plantilla_agente.py` | Plantilla para crear el tuyo. |

Para crear uno: copia `plantilla_agente.py` con otro nombre, cambia el rol y pulsa "Recargar agentes" en la app.

Hay una guía en lenguaje simple en [GUIA FACIL.txt](GUIA%20FACIL.txt) y detalles técnicos en [zz_detalles_tecnicos.md](zz_detalles_tecnicos.md).

### Claude en vez del modelo local (opcional)

1. Copia `env.ejemplo` como `.env` (en la misma carpeta).
2. Pon `PROVEEDOR=anthropic` y tu `ANTHROPIC_API_KEY=...`.
3. En la app pulsa "Permitir internet…" (y quita el bloqueo del firewall si lo habías puesto).
4. Para volver a local: `PROVEEDOR=lmstudio`.

Sin `.env` se usa LM Studio en `http://localhost:1234/v1` con el modelo que esté cargado.

### LangGraph Studio (opcional)

`Abrir LangGraph Studio.bat` (o el botón de la app) arranca `studio.py`, que lanza `langgraph dev` en `127.0.0.1:2024`. Abre una página web (smith.langchain.com) y pide una cuenta gratuita de LangChain; según los avisos del propio proyecto, los agentes y conversaciones se quedan en tu PC y los datos de uso están apagados. Solo para esto necesitas esa cuenta.

### Scripts de Firewall (opcional)

- `Firewall - bloquear internet.ps1` crea reglas de salida en el Firewall de Windows que impiden que el Python de la carpeta `python` (`python.exe` y `pythonw.exe`) se conecte a cualquier dirección que no sea la local (127.0.0.1). **Pide permisos de administrador** (se relanza solo y aparece el aviso de Windows). Con `-IncluirLMStudio` también bloquea los `.exe` de LM Studio en `%LOCALAPPDATA%\Programs\LM Studio`; entonces LM Studio no podrá descargar modelos ni actualizarse.
- `Firewall - permitir internet.ps1` elimina esas reglas (grupo "Agentes LangGraph"). También pide administrador.

Si usas la Opción B (venv), los `.ps1` deben apuntar a tu Python o las reglas no servirán de nada.

## Privacidad y seguridad

- Todo corre en tu equipo: el modelo (LM Studio) y los agentes.
- `agentes/red.py` es una guardia de red dentro de Python: solo deja conectar a `127.0.0.1` y bloquea cualquier otra conexión (se puede abrir desde la app, solo durante esa sesión). También desactiva la telemetría y las trazas de LangSmith/LangChain.
- El Firewall de Windows es una capa extra opcional (ver arriba).
- LM Studio escucha en `127.0.0.1:1234`; no actives "Serve on Local Network".
- Si usas Claude, tu texto se envía a Anthropic por internet.
- La clave de API va **solo** en tu `.env` local, que está en `.gitignore`. Nunca la subas ni la compartas; el repositorio solo trae `env.ejemplo` sin clave.

## Créditos y licencias de terceros

Usa, sin incluirlas, estas librerías (se instalan con `requirements.txt`; cada una con su propia licencia): LangGraph, LangChain (`langchain-core`, `langchain-openai`, `langchain-anthropic`), `langgraph-cli`, Anthropic SDK, OpenAI SDK, entre otras. Además usa LM Studio y los modelos que descargues en él (por ejemplo Qwen), cada uno con sus propias condiciones. Revisa esas licencias antes de redistribuir nada. No he verificado una por una las licencias de las dependencias.

## Licencia

MIT. Ver [LICENSE](LICENSE). Las partes de terceros mantienen sus propias licencias.
