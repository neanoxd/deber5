"""Verifica contratos por MCP/stdio y un reinicio real; no es la investigación del LLM."""

import asyncio
import json
from pathlib import Path
import sys

from mcp import Client
from mcp.client.stdio import StdioServerParameters


async def main() -> None:
    """Inicia dos procesos separados y comprueba respuestas y errores por el protocolo."""
    servidor = Path(__file__).resolve().with_name("server.py")
    parametros = StdioServerParameters(command=sys.executable, args=[str(servidor)], cwd=str(servidor.parent.parent))
    alerta = {"caso_id": "INC-003", "nivel": "alto",
              "motivo": "Cuatro fallos y un acceso exitoso desde la misma IP; requiere investigación"}
    registros = []

    async def llamar(cliente, prueba, herramienta, argumentos, error=False, mensaje=None):
        resultado = await cliente.call_tool(herramienta, argumentos)
        assert resultado.is_error is error, (prueba, resultado)
        if mensaje is not None:
            assert any(mensaje in getattr(contenido, "text", "") for contenido in resultado.content), (prueba, resultado)
        registro = {"prueba": prueba, "herramienta": herramienta,
                    "argumentos": argumentos, "resultado": resultado.model_dump(mode="json", by_alias=True)}
        registros.append(registro)
        print(json.dumps(registro, ensure_ascii=False), flush=True)
        return resultado

    async with Client(parametros) as cliente:
        tools = await cliente.list_tools()
        assert {tool.name for tool in tools.tools} == {"listar_casos", "consultar_eventos", "registrar_alerta"}
        registros.append({"discovery": tools.model_dump(mode="json", by_alias=True)})
        listado = await llamar(cliente, "D1", "listar_casos", {})
        assert [caso["id"] for caso in listado.structured_content["result"]] == ["INC-001", "INC-002", "INC-003"]
        eventos = await llamar(cliente, "D2", "consultar_eventos", {"caso_id": "INC-002"})
        assert len(eventos.structured_content["result"]) == 6
        assert all(evento["evento"] == "LOGIN_FAILED" and evento["usuario"] == "admin" for evento in eventos.structured_content["result"])
        await llamar(cliente, "D3", "consultar_eventos", {"caso_id": "INC-999"}, True, "INC-999")
        await llamar(cliente, "D4", "registrar_alerta", alerta)
        await llamar(cliente, "D5", "registrar_alerta", alerta, True, "duplicada")
        await llamar(cliente, "D6", "registrar_alerta", {"caso_id": "INC-002", "nivel": "critico", "motivo": "Intentos repetidos"}, True, "bajo, medio o alto")
        await llamar(cliente, "D7", "registrar_alerta", {"caso_id": "INC-002", "nivel": "medio", "motivo": "   "}, True, "motivo")

    # El primer contexto cerró el proceso. Este cliente lanza otro servidor sin alertas.
    async with Client(parametros) as cliente:
        await llamar(cliente, "2c: nuevo proceso acepta la misma alerta", "registrar_alerta", alerta)

    destino = servidor.parent.parent / "evidencias" / "verificacion_mcp.json"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps(registros, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("D1–D7 y reinicio del proceso: correctos. No se ha realizado la Parte 3.")


if __name__ == "__main__":
    asyncio.run(main())
