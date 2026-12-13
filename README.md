# Deber 5 — MCP Detective

Actividad de Programación Asistida de Aplicaciones: servidor MCP local por stdio,
con tres herramientas para consultar casos simulados y registrar alertas en memoria.

## Instalar y probar (PowerShell)

```powershell
cd C:\Users\Leandro\Desktop\Deber5
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\mcp.exe version
.\.venv\Scripts\python.exe -m pytest mcp-detective -q
```

Se usó Python 3.13.9 y MCP SDK 2.3.0. `requirements-lock.txt` conserva las
versiones resueltas en Windows; para repetir exactamente ese entorno se puede
instalar con `python -m pip install -r requirements-lock.txt` desde el entorno virtual.
Si la caché de pip se demora en este equipo, el comando que funcionó fue
`.\.venv\Scripts\python.exe -m pip --isolated install --no-cache-dir -r requirements.txt`.

## Inspector

Se necesita Node.js con `npx` en el PATH. Para iniciar con el Python ya instalado:

```powershell
npx.cmd -y @modelcontextprotocol/inspector@2.13.0 --web "$PWD\.venv\Scripts\python.exe" "$PWD\mcp-detective\server.py"
```

Abrir la URL local que muestra el Inspector, conectar `python.exe` y entrar a
Tools. La URL tiene un token local temporal: no copiarla al repositorio.

El comando del enunciado también existe:

```powershell
.\.venv\Scripts\mcp.exe dev mcp-detective/server.py
```

En SDK 2.3.0, `mcp dev` inicia el Inspector usando `uv run`; si no se tiene `uv`,
usar el comando `npx` anterior, que apunta directamente al entorno ya verificado
y mantiene la versión del SDK. No se cambió el transporte: el servidor usa stdio.

| Prueba | Llamada | Resultado esperado |
| --- | --- | --- |
| D1 | `listar_casos()` | INC-001, INC-002 e INC-003; 2, 6 y 5 eventos |
| D2 | `consultar_eventos("INC-002")` | Seis fallos de admin |
| D3 | `consultar_eventos("INC-999")` | Error: el caso no existe |
| D4 | `registrar_alerta("INC-003", "alto", "Cuatro fallos y un acceso exitoso desde la misma IP; requiere investigación")` | estado registrada |
| D5 | Repetir D4 sin reiniciar | Error de alerta duplicada |
| D6 | `registrar_alerta("INC-002", "critico", "Intentos repetidos")` | Error de nivel |
| D7 | `registrar_alerta("INC-002", "medio", "   ")` | Error de motivo en blanco |

Para comprobar la memoria, desconectar el servidor en el Inspector y conectarlo
de nuevo: eso termina el subproceso y lanza uno nuevo. Repetir D4; ahora se acepta.
También se puede cerrar el Inspector y volver a ejecutar el comando de inicio.

Una comprobación adicional, sin LLM, invoca las tools mediante MCP/stdio y lanza
dos procesos consecutivos:

```powershell
.\.venv\Scripts\python.exe mcp-detective/verificar_mcp.py
```

Los resultados se guardan en `evidencias/verificacion_mcp.json`. Este cliente de
pruebas pertenece a la Parte 2: **no reemplaza la investigación de la Parte 3**.

## Conectar Codex y realizar la Parte 3

Registrar el servidor con rutas absolutas y el Python de `.venv`:

```powershell
codex mcp add mcp-detective -- "C:\Users\Leandro\Desktop\Deber5\.venv\Scripts\python.exe" "C:\Users\Leandro\Desktop\Deber5\mcp-detective\server.py"
codex mcp get mcp-detective
```

El servidor está registrado por stdio. El 13 de diciembre de 2026 se realizó
la investigación de la Parte 3 en una conversación nueva de Codex, sin leer antes
los archivos de implementación, eventos, pruebas ni respuestas. El agente descubrió
las tres herramientas y obtuvo toda la evidencia de eventos mediante llamadas
reales a `listar_casos` y `consultar_eventos`. La traza con nombres, argumentos y
resultados permanece visible en esa conversación; el detalle está en `respuestas.md`.

En Codex Desktop también se puede añadir un servidor MCP por stdio desde su
configuración, con esos mismos valores de command y args. Después abrir una
**conversación nueva**, sin copiar el enunciado con los eventos ni esta conversación.
Usar el texto de `PARTE3.md`, que no contiene eventos ni conclusiones.

Comprobar que el agente descubre las tres herramientas y que las invoca con
argumentos y resultados visibles. Guardar una captura real como
`evidencias/agente_tools.png`. No usar como reemplazo una captura de pytest,
del Inspector o de `verificar_mcp.py`.

## Nota sobre la versión del SDK

La lógica lanza `ValueError` al rechazar entradas. SDK 2.3.0 oculta el mensaje de
las excepciones inesperadas, por lo que las dos tools con validación convierten
exclusivamente esos `ValueError` en `ToolError`, conservando su explicación.
El cliente recibe `isError: true`, nunca una confirmación falsa. Esta adaptación
se comprobó por el protocolo y sigue la [documentación oficial sobre errores](https://py.sdk.modelcontextprotocol.io/servers/handling-errors/).

## Estado de la entrega

- [Pull request #1 de deber5 hacia main](https://github.com/neanoxd/deber5/pull/1).
- Implementación: lista, exactamente tres tools, datos del enunciado y memoria local.
- Pytest: 19 pruebas pasan; dependencias verificadas con `pip check`.
- Inspector: D1–D7 ejecutados y reinicio comprobado; capturas en `evidencias/`.
- Parte 3: llamadas reales completadas en una conversación nueva; alerta alta de INC-003 registrada y error de INC-999 recibido. Se conserva la captura aportada por el usuario en `evidencias/agente_tools.png` y la traza textual en `evidencias/traza_parte3.json`.
- Reflexión: `respuestas.md` incluye arquitectura, evidencia y validación; leer y adaptar con palabras propias.
- La captura aportada muestra los resultados del listado, pero no incluye el nombre de la herramienta ni sus argumentos. Se conserva tal como fue suministrada, por indicación del usuario; la transcripción JSON complementa la evidencia y no sustituye la captura exigida por el enunciado.
