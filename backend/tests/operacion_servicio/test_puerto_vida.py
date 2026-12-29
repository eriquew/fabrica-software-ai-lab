import builtins
import socket

from modulos.operacion_servicio.aplicacion.comprobar_vida import comprobarVida
from modulos.operacion_servicio.dominio.puerto_vida import EstadoVida


def _prohibido(*args, **kwargs):
    raise AssertionError("la comprobación de vida no debe usar recursos externos")


def test_comprobar_vida_indica_que_el_proceso_esta_vivo():
    assert comprobarVida().value == "vivo"


def test_comprobar_vida_responde_siempre_mientras_el_proceso_ejecuta():
    respuestas = [comprobarVida() for _ in range(1000)]

    assert respuestas == [EstadoVida.VIVO] * 1000


def test_comprobar_vida_no_usa_red_ni_archivos(monkeypatch):
    with monkeypatch.context() as parche:
        parche.setattr(socket, "socket", _prohibido)
        parche.setattr(socket, "create_connection", _prohibido)
        parche.setattr(builtins, "open", _prohibido)

        estado = comprobarVida()

    assert estado is EstadoVida.VIVO
