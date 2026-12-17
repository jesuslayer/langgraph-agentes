**English** | [Español](README.es.md)

# LangGraph Agents (local)

A small kit for trying out AI agents built with LangGraph that use a local LM Studio model, with a windowed app, a console chat and an internet block enabled by default.

The app interface and some guides are in Spanish.

## Who can use it?

Anyone with **Windows** and **LM Studio** installed with a downloaded model (`qwen/qwen3.5-9b` is recommended), and a machine able to run that model. It works without internet once everything is installed. Level: **Basic** to use it; **Intermediate** for the initial installation, because you have to prepare the `python` folder (see Installation).

## Requirements

- Windows (the launchers are `.bat` and `.ps1`; the code uses `CREATE_NO_WINDOW`, which is Windows-specific).
- [LM Studio](https://lmstudio.ai) with a downloaded model. The `Iniciar LM Studio.bat` script loads `qwen/qwen3.5-9b` (and leaves the line for `qwen/qwen3.5-35b-a3b` commented out, for large agents).
- Python. The project documentation refers to its own Python 3.13; other versions have not been verified.
- The libraries in `requirements.txt` (pinned versions; includes `langgraph`, `langchain-openai`, `langchain-anthropic`, `langgraph-cli`, etc.).
- Optional: an Anthropic API key, only if you want to use Claude instead of the local model (it costs money and needs internet).

## Installation

The `.bat` files and the app expect a Python **inside a folder called `python` next to the files**, that is, `python\python.exe` (and `python\pythonw.exe` for the firewall). That folder is not in the repository. Two ways to solve it:

### Option A: create the `python` folder (nothing needs to change)

1. Install Python 3.13 with the python.org installer. Under "Customize installation", choose as the destination a folder called `python` inside this project (adding it to PATH is not needed). It must include tcl/tk, which the windowed app needs.
2. Open a console in the project folder and install the libraries:
   `python\python.exe -m pip install -r requirements.txt`
3. Install LM Studio and download the `qwen/qwen3.5-9b` model.

### Option B: use a virtual environment

1. `python -m venv .venv` and then `.venv\Scripts\python.exe -m pip install -r requirements.txt`
2. Replace `python\python.exe` with `.venv\Scripts\python.exe` in these files: `chat.bat`, `Abrir LangGraph Studio.bat`, and the line `subprocess.Popen([str(CARPETA / "python" / "python.exe"), ...` of `app_escritorio.pyw`. In the Firewall `.ps1` files, the line `$programas = @("$carpeta\python\python.exe", ...)`.

## Usage

1. Open LM Studio and load a model, or run `Iniciar LM Studio.bat` (it starts the server and loads `qwen/qwen3.5-9b`; it requires `lms.exe` to be in `%USERPROFILE%\.lmstudio\bin\`).
2. Open the windowed app. There is no shortcut in the repository; the natural way is to run `app_escritorio.pyw` with the Python from the folder (for example `python\pythonw.exe app_escritorio.pyw`; I have not tested this command, it is what can be deduced from the files).
3. Pick an agent in the menu at the top and type at the bottom. On the right you can see the agent's graph.
4. Console alternative: double-click `chat.bat` (it uses `agente_herramientas`), or from a console `chat.bat agente_simple`.

Included agents (`agentes/` folder):

| File | What it does |
|---|---|
| `agente_simple.py` | Chatbot with memory. |
| `agente_herramientas.py` | Decides when to use tools: calculator, units, date. |
| `agente_equipo.py` | Three agents in a chain (researcher, writer, reviewer); you give it a topic for a video script. |
| `plantilla_agente.py` | Template for creating your own. |

To create one: copy `plantilla_agente.py` under another name, change the role and click "Recargar agentes" in the app.

There is a plain-language guide in [GUIA FACIL.txt](GUIA%20FACIL.txt) (in Spanish) and technical details in [zz_detalles_tecnicos.md](zz_detalles_tecnicos.md) (in Spanish).

### Claude instead of the local model (optional)

1. Copy `env.ejemplo` as `.env` (in the same folder).
2. Set `PROVEEDOR=anthropic` and your `ANTHROPIC_API_KEY=...`.
3. In the app click "Permitir internet…" (and remove the firewall block if you had set it).
4. To go back to local: `PROVEEDOR=lmstudio`.

Without `.env`, LM Studio is used at `http://localhost:1234/v1` with whichever model is loaded.

### LangGraph Studio (optional)

`Abrir LangGraph Studio.bat` (or the app's button) starts `studio.py`, which launches `langgraph dev` at `127.0.0.1:2024`. It opens a web page (smith.langchain.com) and asks for a free LangChain account; according to the project's own notices, the agents and conversations stay on your PC and usage data is turned off. You only need that account for this.

### Firewall scripts (optional)

- `Firewall - bloquear internet.ps1` creates outbound rules in Windows Firewall that prevent the Python in the `python` folder (`python.exe` and `pythonw.exe`) from connecting to any address other than the local one (127.0.0.1). **It asks for administrator permissions** (it relaunches itself and the Windows prompt appears). With `-IncluirLMStudio` it also blocks LM Studio's `.exe` files in `%LOCALAPPDATA%\Programs\LM Studio`; LM Studio will then not be able to download models or update.
- `Firewall - permitir internet.ps1` removes those rules (group "Agentes LangGraph"). It also asks for administrator.

If you use Option B (venv), the `.ps1` files must point to your Python or the rules will be useless.

## Privacy and security

- Everything runs on your machine: the model (LM Studio) and the agents.
- `agentes/red.py` is a network guard inside Python: it only allows connections to `127.0.0.1` and blocks any other connection (it can be opened from the app, only for that session). It also disables LangSmith/LangChain telemetry and tracing.
- Windows Firewall is an optional extra layer (see above).
- LM Studio listens on `127.0.0.1:1234`; do not enable "Serve on Local Network".
- If you use Claude, your text is sent to Anthropic over the internet.
- The API key goes **only** in your local `.env`, which is in `.gitignore`. Never upload or share it; the repository only ships `env.ejemplo` without a key.

## Credits and third-party licenses

It uses, without including them, these libraries (installed with `requirements.txt`; each with its own license): LangGraph, LangChain (`langchain-core`, `langchain-openai`, `langchain-anthropic`), `langgraph-cli`, Anthropic SDK, OpenAI SDK, among others. It also uses LM Studio and the models you download in it (for example Qwen), each with its own terms. Review those licenses before redistributing anything. I have not verified the licenses of the dependencies one by one.

## License

MIT. See [LICENSE](LICENSE). Third-party parts keep their own licenses.
