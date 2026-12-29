from fastapi import APIRouter
from fastapi.testclient import TestClient
from main import crear_app
from modulos.operacion_servicio import public


def test_la_aplicacion_monta_las_rutas_del_modulo_operacion_servicio(monkeypatch):
    router = APIRouter()

    @router.get("/sonda-de-montaje")
    def sonda() -> dict[str, bool]:
        return {"montado": True}

    monkeypatch.setattr(public, "router", router)

    respuesta = TestClient(crear_app()).get("/sonda-de-montaje")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"montado": True}
