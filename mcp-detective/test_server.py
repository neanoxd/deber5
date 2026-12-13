"""Pruebas de contratos y aislamiento del almacenamiento del servidor."""

import pytest

from server import AlmacenCasos


@pytest.fixture
def almacen() -> AlmacenCasos:
    """Cada prueba comienza con alertas vacías, sin depender del orden."""
    return AlmacenCasos()


def test_listar_casos_exactos(almacen):
    assert almacen.listar_casos() == [
        {"id": "INC-001", "sistema": "portal_acceso", "cantidad_eventos": 2},
        {"id": "INC-002", "sistema": "portal_acceso", "cantidad_eventos": 6},
        {"id": "INC-003", "sistema": "panel_administracion", "cantidad_eventos": 5},
    ]


def test_consultar_caso_desconocido(almacen):
    with pytest.raises(ValueError, match="INC-999.*no existe"):
        almacen.consultar_eventos("INC-999")


def test_eventos_inc002_exactos(almacen):
    assert almacen.consultar_eventos("INC-002") == [
        {"hora": f"02:{minuto}", "usuario": "admin", "ip": "203.0.113.25",
         "evento": "LOGIN_FAILED"}
        for minuto in range(10, 16)
    ]


def test_registro_valido(almacen):
    assert almacen.registrar_alerta("INC-003", "alto", "Requiere investigación") == {
        "caso_id": "INC-003", "nivel": "alto", "motivo": "Requiere investigación",
        "estado": "registrada",
    }


def test_duplicado_en_misma_instancia(almacen):
    almacen.registrar_alerta("INC-003", "alto", "Primera alerta")
    with pytest.raises(ValueError, match="duplicada.*INC-003"):
        almacen.registrar_alerta("INC-003", "bajo", "Otro motivo")


@pytest.mark.parametrize("nivel", ["critico", "ALTO", "", None, 7])
def test_rechaza_nivel_invalido_sin_guardar(almacen, nivel):
    with pytest.raises(ValueError, match="bajo, medio o alto"):
        almacen.registrar_alerta("INC-002", nivel, "Intentos repetidos")
    assert almacen.registrar_alerta("INC-002", "medio", "Intentos repetidos")["estado"] == "registrada"


@pytest.mark.parametrize("motivo", ["", "   ", "\t\n", None, 42])
def test_rechaza_motivo_invalido_sin_guardar(almacen, motivo):
    with pytest.raises(ValueError, match="motivo"):
        almacen.registrar_alerta("INC-002", "medio", motivo)
    assert almacen.registrar_alerta("INC-002", "medio", "Motivo válido")["estado"] == "registrada"


def test_rechaza_alerta_caso_desconocido(almacen):
    with pytest.raises(ValueError, match="INC-999.*no existe"):
        almacen.registrar_alerta("INC-999", "alto", "No existe")


def test_otra_instancia_no_comparte_alertas(almacen):
    almacen.registrar_alerta("INC-003", "alto", "Revisión")
    assert AlmacenCasos().registrar_alerta("INC-003", "alto", "Revisión")["estado"] == "registrada"


def test_consulta_no_permite_alterar_datos(almacen):
    eventos = almacen.consultar_eventos("INC-002")
    eventos[0]["evento"] = "MODIFICADO"
    assert almacen.consultar_eventos("INC-002")[0]["evento"] == "LOGIN_FAILED"


def test_carga_independiente_directorio_actual(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert len(AlmacenCasos().listar_casos()) == 3
