# Deber 5 — Reflexión

> Borrador de apoyo: leer y adaptar con palabras propias antes de entregar.
> La Parte 3 y su captura real todavía deben completarse en una conversación nueva.

## 1. Arquitectura

El LLM interpreta la solicitud, elige una herramienta y propone sus argumentos.
El harness o host mantiene la conversación, ofrece las herramientas al modelo y
coordina su uso. El cliente MCP inicia la conexión por stdio, descubre las tools,
envía las llamadas y recibe sus resultados. El servidor valida los argumentos,
consulta los casos y guarda las alertas. Python se ejecuta en el proceso del
servidor que el host lanza con el intérprete del entorno virtual; el LLM no
ejecuta Python por sí mismo.

## 2. Evidencia

El conjunto del ejercicio muestra en INC-003 cuatro fallos seguidos de un acceso
exitoso, con el mismo usuario y la misma IP. Merece investigar si hubo intentos
de adivinar una contraseña. Los registros no identifican a la persona que usó
la cuenta ni demuestran que el acceso fuera no autorizado: también podría ser
un usuario legítimo que finalmente ingresó la contraseña correcta. Una alerta
de nivel alto prioriza una revisión; no certifica una intrusión.

Esta explicación se basa en el conjunto conocido durante la implementación.
Para acreditar la Parte 3, el agente de la conversación nueva debe obtener y
justificar su respuesta usando exclusivamente los resultados de las tools.

## 3. Validación y seguridad

El servidor rechaza INC-999, los niveles distintos de bajo/medio/alto, los motivos
vacíos o en blanco y las alertas duplicadas. Esas reglas se verifican antes de
guardar una alerta. La lógica lanza ValueError; las tools adaptan esos errores
a ToolError de MCP 2.3.0 para conservar el mensaje comprensible y marcar el
resultado como error. El SDK también comprueba los tipos de los argumentos.

Confiar solo en el modelo sería insuficiente porque puede producir un argumento
incorrecto y otro cliente también puede llamar al servidor. El servidor garantiza
esas reglas deterministas, conserva una sola alerta por caso durante la vida del
proceso y confirma la escritura real en memoria. Una respuesta textual del LLM
por sí sola no garantiza ninguna de esas acciones.

## Agente, conexión y verificación

Se usó Codex Desktop para la implementación y las verificaciones. Se comprobó
la conexión cliente-servidor sin LLM mediante MCP Inspector 2.13.0: descubrió
exactamente tres tools y D1–D7 dieron lo esperado. El cliente adicional de prueba
usó MCP/stdio y verificó también un proceso nuevo sin alertas anteriores.
Pytest ejecutó 19 pruebas correctas.

El servidor también quedó registrado en Codex; `codex mcp get mcp-detective`
confirmó que está habilitado por stdio con las rutas del entorno y del servidor.
Ver la configuración no equivale a demostrar que el agente invocó las tools.

**Pendiente:** acreditar la conexión del agente en la conversación nueva con
las llamadas reales y guardar `evidencias/agente_tools.png`. Lo anterior comprueba
el servidor, pero todavía no acredita el razonamiento ni las llamadas de la Parte 3.

## Instrucciones breves

Con Python 3.11+ y Node.js disponibles, desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest mcp-detective -q
npx.cmd -y @modelcontextprotocol/inspector@2.13.0 --web "$PWD\.venv\Scripts\python.exe" "$PWD\mcp-detective\server.py"
codex mcp add mcp-detective -- "C:\Users\Leandro\Desktop\Deber5\.venv\Scripts\python.exe" "C:\Users\Leandro\Desktop\Deber5\mcp-detective\server.py"
```

Conectar el servidor en el Inspector. Para el agente, abrir una conversación
nueva tras registrarlo y usar `PARTE3.md`. Ajustar las rutas si cambia la carpeta.
Las alertas se pierden al reiniciar el proceso y no se comparten entre Inspector
y agente. No se necesitan cuentas, tokens ni contraseñas para el servidor local.
