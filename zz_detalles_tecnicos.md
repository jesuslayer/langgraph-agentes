# Agentes LangGraph (100 % local)

## Usarlo

1. Abre LM Studio y carga un modelo, o pulsa **Iniciar LM Studio** en la app
   (o doble clic en `Iniciar LM Studio.bat`). Recomendado: `qwen/qwen3.5-9b`.
2. Doble clic en **Agentes LangGraph**, el acceso directo del escritorio.
3. Elige un agente arriba y escribe. A la derecha ves su grafo, con el paso actual en amarillo.

También puedes chatear en consola con `chat.bat` o `chat.bat agente_simple`.

## Agentes incluidos (carpeta `agentes/`)

| Archivo | Qué hace |
|---|---|
| `agente_simple.py` | Chatbot con memoria. El grafo más pequeño. |
| `agente_herramientas.py` | Decide cuándo usar herramientas (calculadora, unidades, fecha). |
| `agente_equipo.py` | Tres agentes en cadena: investigador → escritor → revisor (con bucle de corrección). |
| `plantilla_agente.py` | Plantilla para crear el tuyo. |

## Crear un agente nuevo

1. Copia `agentes/plantilla_agente.py` como `agentes/mi_agente.py`.
2. Cambia `SISTEMA` (el rol) y las herramientas.
3. En la app pulsa **Recargar agentes**: aparece en la lista.

Herramientas nuevas: añade una función con `@tool` en `agentes/herramientas.py` y
ponla en la lista `TODAS`. El docstring es lo que el modelo lee para decidir cuándo usarla.

## Privacidad: sin internet salvo que tú lo permitas

Hay tres capas:

1. **Telemetría apagada.** `agentes/red.py` desactiva LangSmith y las trazas de
   LangChain aunque haya claves en el sistema.
2. **Guardia de red en Python** (siempre activa). Solo deja conectar a `127.0.0.1`
   (LM Studio). Cualquier otro intento se bloquea y aparece en rojo en el chat.
   El botón **Permitir internet…** lo abre solo durante esa sesión.
3. **Firewall de Windows** (opcional, el bloqueo más fuerte). Ejecuta
   `Firewall - bloquear internet.ps1` (clic derecho → Ejecutar con PowerShell y acepta
   el aviso de administrador). Bloquea al Python de esta carpeta, que es un Python
   propio, así que tu otro Python no se ve afectado.
   - Con `-IncluirLMStudio` bloquea también LM Studio. La API local sigue
     funcionando, pero LM Studio no podrá descargar modelos ni actualizarse.
   - Para quitarlo: `Firewall - permitir internet.ps1`.

LM Studio escucha solo en `127.0.0.1:1234`, así que tampoco es accesible desde tu red.
No actives "Serve on Local Network" en LM Studio.

## Usar Claude en vez del modelo local (necesita internet)

Copia `env.ejemplo` como `.env`, pon `PROVEEDOR=anthropic` y tu `ANTHROPIC_API_KEY`,
y en la app pulsa **Permitir internet…** (quita también el bloqueo del Firewall si lo pusiste).

## Estructura

```
python/               Python 3.13 propio del proyecto (con LangGraph instalado)
agentes/              tus agentes, herramientas, modelo y guardia de red
app_escritorio.pyw    la app de ventana
chat.py / chat.bat    chat en consola
requirements.txt      versiones exactas instaladas
```

Para reinstalar las librerías:
`uv pip install --python python\python.exe -r requirements.txt`
