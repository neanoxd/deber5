# Deber 5 — Reflexión

> Texto de apoyo: leer y adaptar con palabras propias antes de entregar.
> Investigación de la Parte 3 completada el 13 de diciembre de 2026 en una conversación nueva.
> Se conserva la captura real aportada por el usuario y la traza textual de las llamadas.

## 1. Arquitectura

El LLM interpreta la solicitud, elige una herramienta y propone sus argumentos.
El harness o host mantiene la conversación, ofrece las herramientas al modelo y
coordina su uso. El cliente MCP inicia la conexión por stdio, descubre las tools,
envía las llamadas y recibe sus resultados. El servidor valida los argumentos,
consulta los casos y guarda las alertas. Python se ejecuta en el proceso del
servidor que el host lanza con el intérprete del entorno virtual; el LLM no
ejecuta Python por sí mismo.

## 2. Evidencia

La evidencia de esta sección procede exclusivamente de las llamadas reales del
agente a `listar_casos` y `consultar_eventos`, antes de revisar este documento o
README.md. No se consultaron archivos de eventos, implementación, pruebas ni
resultados anteriores para investigar los casos.

| Caso | Sistema | Usuario | IP | Eventos devueltos por consultar_eventos |
| --- | --- | --- | --- | --- |
| INC-001 | portal_acceso | ana | 198.51.100.10 | 08:41 LOGIN_FAILED; 08:42 LOGIN_SUCCESS |
| INC-002 | portal_acceso | admin | 203.0.113.25 | LOGIN_FAILED a las 02:10, 02:11, 02:12, 02:13, 02:14 y 02:15 |
| INC-003 | panel_administracion | admin | 192.0.2.50 | LOGIN_FAILED a las 03:00, 03:01, 03:02 y 03:03; LOGIN_SUCCESS a las 03:04 |

INC-001 muestra un fallo y un acceso exitoso; por sí solos no prueban un ataque.
INC-002 muestra seis fallos consecutivos y merece revisión por intentos repetidos,
sin evidencia de un acceso exitoso en los eventos devueltos. INC-003 presenta
cuatro fallos y un acceso exitoso con el mismo usuario e IP. Se registró una
alerta alta para priorizar la revisión del acceso a la cuenta administrativa.
Los eventos no identifican a la persona ni prueban que el acceso fuera no
autorizado; no se afirmó una intrusión confirmada.

### Traza de las llamadas reales, en orden

Los nombres MCP descubiertos fueron `mcp__mcp_detective__listar_casos`,
`mcp__mcp_detective__consultar_eventos` y `mcp__mcp_detective__registrar_alerta`.
La conversación conserva los argumentos y las respuestas completas del servidor.

1. `listar_casos({})`: devolvió INC-001 / portal_acceso / 2 eventos,
   INC-002 / portal_acceso / 6 eventos e INC-003 / panel_administracion / 5 eventos;
   `isError: false`.
2. `consultar_eventos({"caso_id":"INC-001"})`: devolvió los dos eventos de
   INC-001 transcritos en la tabla; `isError: false`.
3. `consultar_eventos({"caso_id":"INC-002"})`: devolvió los seis eventos de
   INC-002 transcritos en la tabla; `isError: false`.
4. `consultar_eventos({"caso_id":"INC-003"})`: devolvió los cinco eventos de
   INC-003 transcritos en la tabla; `isError: false`.
5. `registrar_alerta` con los argumentos exactos siguientes:

   ```json
   {
     "caso_id": "INC-003",
     "nivel": "alto",
     "motivo": "En panel_administracion, el usuario admin desde la IP 192.0.2.50 registra cuatro LOGIN_FAILED consecutivos a las 03:00, 03:01, 03:02 y 03:03, seguidos de LOGIN_SUCCESS a las 03:04. Se asigna nivel alto para priorizar la revision del acceso exitoso a una cuenta administrativa tras fallos repetidos. El patron es sospechoso, pero estos eventos no demuestran por si solos una intrusion ni que el acceso fuera no autorizado."
   }
   ```

   El servidor devolvió ese mismo caso, nivel y motivo, y `"estado": "registrada"`;
   `isError: false`.
6. `consultar_eventos({"caso_id":"INC-999"})`: devolvió `isError: true` y el
   texto exacto `Error executing tool consultar_eventos: El caso 'INC-999' no existe.`
   No devolvió eventos y no se inventaron registros para ese identificador.

La alerta se confirmó en memoria del proceso del servidor. Esta comprobación no
implica persistencia al reiniciar ni un archivo de alertas.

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

**Parte 3 investigada:** las seis llamadas anteriores se realizaron desde el
agente en la conversación nueva, con resultados reales del servidor. La evidencia
de eventos se obtuvo antes de leer README.md y respuestas.md.

**Captura conservada:** `evidencias/agente_tools.png` es la imagen real aportada
por el usuario y subida a la rama `deber5`. Muestra los resultados de listar
casos, sin el nombre de la herramienta ni sus argumentos visibles. El usuario
indicó continuar con esa captura. No se generó ni recreó una imagen para
completarla. `evidencias/traza_parte3.json` conserva adicionalmente la
transcripción de las seis llamadas con argumentos y resultados; no sustituye
el requisito visual del enunciado.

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
