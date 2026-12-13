"""Servidor MCP Detective: consulta de casos y alertas simuladas en memoria."""

import json
from pathlib import Path
from threading import Lock

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


class AlmacenCasos:
    """Carga los casos del proyecto y conserva una alerta por caso en memoria."""

    def __init__(self) -> None:
        ruta = Path(__file__).resolve().with_name("casos.json")
        self._casos = json.loads(ruta.read_text(encoding="utf-8"))
        self._alertas: dict[str, dict] = {}
        self._lock = Lock()

    def _validar_caso(self, caso_id: str) -> None:
        if not isinstance(caso_id, str) or caso_id not in self._casos:
            raise ValueError(f"El caso {caso_id!r} no existe.")

    def listar_casos(self) -> list[dict]:
        """Devuelve identificador, sistema y cantidad de eventos, sin conclusiones."""
        return [
            {"id": caso_id, "sistema": caso["sistema"],
             "cantidad_eventos": len(caso["eventos"])}
            for caso_id, caso in self._casos.items()
        ]

    def consultar_eventos(self, caso_id: str) -> list[dict]:
        """Devuelve una copia de los eventos exactos o rechaza un caso desconocido."""
        self._validar_caso(caso_id)
        return [evento.copy() for evento in self._casos[caso_id]["eventos"]]

    def registrar_alerta(self, caso_id: str, nivel: str, motivo: str) -> dict:
        """Valida y guarda una alerta por caso; rechaza duplicados sin sobrescribir."""
        self._validar_caso(caso_id)
        if not isinstance(nivel, str) or nivel not in ("bajo", "medio", "alto"):
            raise ValueError("El nivel debe ser exclusivamente bajo, medio o alto.")
        if not isinstance(motivo, str) or not motivo.strip():
            raise ValueError("El motivo debe ser texto y no puede estar vacío ni en blanco.")
        with self._lock:
            if caso_id in self._alertas:
                raise ValueError(f"Alerta duplicada: el caso {caso_id} ya tiene una alerta registrada.")
            alerta = {"caso_id": caso_id, "nivel": nivel,
                      "motivo": motivo, "estado": "registrada"}
            self._alertas[caso_id] = alerta
            return alerta.copy()


mcp = MCPServer("MCP Detective")
almacen = AlmacenCasos()


@mcp.tool()
def listar_casos() -> list[dict]:
    """Lista los identificadores, sistemas y cantidades de eventos, sin clasificar casos."""
    return almacen.listar_casos()


@mcp.tool()
def consultar_eventos(caso_id: str) -> list[dict]:
    """Consulta los eventos exactos de un caso; falla si el identificador no existe."""
    try:
        return almacen.consultar_eventos(caso_id)
    except ValueError as error:
        # SDK 2.3 oculta excepciones inesperadas; ToolError expone la validación.
        raise ToolError(str(error)) from error


@mcp.tool()
def registrar_alerta(caso_id: str, nivel: str, motivo: str) -> dict:
    """Registra en memoria una alerta por caso con nivel bajo/medio/alto y motivo no blanco."""
    try:
        return almacen.registrar_alerta(caso_id, nivel, motivo)
    except ValueError as error:
        raise ToolError(str(error)) from error


if __name__ == "__main__":
    mcp.run(transport="stdio")
