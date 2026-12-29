"""Ruta de vida `GET /health` (SPEC-014, contrato api/operacion-servicio.yaml)."""

import pytest
from fastapi.testclient import TestClient
from main import crear_app


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(crear_app())


def test_rf01_rf02_health_responde_con_exito_sin_credenciales(cliente):
    respuesta = cliente.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "vivo"


def test_rf05_la_respuesta_contiene_solo_el_estado(cliente):
    respuesta = cliente.get("/health")

    assert respuesta.headers["content-type"] == "application/json"
    assert respuesta.json() == {"estado": "vivo"}


def test_el_esquema_de_la_ruta_cumple_el_contrato(cliente):
    esquema = cliente.app.openapi()
    operacion = esquema["paths"]["/health"]["get"]
    respuesta = esquema["components"]["schemas"]["RespuestaVida"]

    assert operacion["operationId"] == "consultarVida"
    assert "security" not in operacion
    assert respuesta["required"] == ["estado"]
    assert respuesta["additionalProperties"] is False
