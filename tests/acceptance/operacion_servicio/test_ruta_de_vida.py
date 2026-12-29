"""Aceptación de la ruta de vida (SPEC-014, RF-01 a RF-07).

El servicio se prueba como lo ve un cliente: un proceso uvicorn aparte, por HTTP.
"""

import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx2
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

RAIZ = Path(__file__).resolve().parents[3]
BACKEND = RAIZ / "backend"
ANFITRION = "127.0.0.1"
RUTA = "/health"
CUERPO_VIVO = {"estado": "vivo"}
# Cabeceras propias del transporte HTTP; cualquier otra sería un dato adicional.
CABECERAS_DE_TRANSPORTE = {"content-length", "content-type", "date", "server"}

scenarios(str(RAIZ / "features" / "operacion-servicio" / "ruta-de-vida.feature"))


def puerto_libre():
    with socket.socket() as enchufe:
        enchufe.bind((ANFITRION, 0))
        return enchufe.getsockname()[1]


class Servicio:
    """Proceso del servicio bajo prueba."""

    def __init__(self):
        self.puerto = puerto_libre()
        self.proceso = None
        self.cliente = httpx2.Client(
            base_url=f"http://{ANFITRION}:{self.puerto}",
            timeout=5.0,
            trust_env=False,
        )

    def iniciar(self, entorno=None):
        # La salida va a un archivo: una tubería sin leer bloquearía el proceso.
        with tempfile.TemporaryFile() as salida:
            self.proceso = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "main:app",
                    "--host",
                    ANFITRION,
                    "--port",
                    str(self.puerto),
                ],
                cwd=BACKEND,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(entorno or {})},
                stdout=salida,
                stderr=subprocess.STDOUT,
            )
            self._esperar_que_atienda(salida)

    def _esperar_que_atienda(self, salida):
        # Solo espera la conexión TCP: el éxito de la ruta lo juzga cada escenario.
        limite = time.monotonic() + 20
        while time.monotonic() < limite and self.en_ejecucion():
            try:
                with socket.create_connection((ANFITRION, self.puerto), timeout=1):
                    return
            except OSError:
                time.sleep(0.05)
        salida.seek(0)
        pytest.fail(f"El servicio no atendió:\n{salida.read().decode()}")

    def en_ejecucion(self):
        return self.proceso is not None and self.proceso.poll() is None

    def detener(self):
        if self.proceso is None:
            return
        self.proceso.terminate()
        try:
            self.proceso.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proceso.kill()
            self.proceso.wait()

    def consultar(self):
        return self.cliente.get(RUTA)


@pytest.fixture
def servicio():
    instancia = Servicio()
    try:
        yield instancia
    finally:
        instancia.cliente.close()
        instancia.detener()


@pytest.fixture
def puerto_sin_base_de_datos():
    """Puerto reservado sin escucha: toda conexión a él es rechazada."""
    with socket.socket() as enchufe:
        enchufe.bind((ANFITRION, 0))
        yield enchufe.getsockname()[1]


def comprobar_exito(respuesta):
    assert respuesta.status_code == 200, respuesta.text


def comprobar_vivo(respuesta):
    comprobar_exito(respuesta)
    assert respuesta.json() == CUERPO_VIVO


@given("el proceso del servicio está en ejecución")
def proceso_en_ejecucion(servicio):
    servicio.iniciar()
    assert servicio.en_ejecucion()


@given("el proceso del servicio no está en ejecución")
def proceso_detenido(servicio):
    # Se arranca y se detiene: el silencio se mide donde antes había servicio.
    servicio.iniciar()
    servicio.detener()
    assert not servicio.en_ejecucion()


@given("la base de datos no está disponible")
def base_de_datos_no_disponible(servicio, puerto_sin_base_de_datos):
    # Reinicia el servicio con la base de datos apuntando a un puerto que rechaza.
    servicio.detener()
    url = f"postgresql://{ANFITRION}:{puerto_sin_base_de_datos}/sin_servicio"
    servicio.iniciar({"DATABASE_URL": url})
    with pytest.raises(OSError):
        socket.create_connection((ANFITRION, puerto_sin_base_de_datos), timeout=1)


@when("se consulta la ruta de vida sin credenciales", target_fixture="respuestas")
def consultar_sin_credenciales(servicio):
    respuesta = servicio.consultar()
    assert "authorization" not in respuesta.request.headers
    assert "cookie" not in respuesta.request.headers
    return [respuesta]


@when("se consulta la ruta de vida", target_fixture="respuestas")
def consultar_una_vez(servicio):
    try:
        return [servicio.consultar()]
    except httpx2.TransportError:
        # Silencio: no hay respuesta que evaluar.
        return []


@when("se consultan 100 veces la ruta de vida", target_fixture="mediciones")
def consultar_midiendo(servicio):
    mediciones = []
    for _ in range(100):
        inicio = time.perf_counter()
        respuesta = servicio.consultar()
        mediciones.append((respuesta, (time.perf_counter() - inicio) * 1000))
    return mediciones


@when(
    parsers.parse("se consulta la ruta de vida {veces:d} veces seguidas"),
    target_fixture="respuestas",
)
def consultar_seguidas(servicio, veces):
    return [servicio.consultar() for _ in range(veces)]


@then("el sistema responde con éxito")
def responde_con_exito(respuestas):
    assert len(respuestas) == 1
    comprobar_exito(respuestas[0])


@then("el cuerpo indica que el proceso está vivo")
def cuerpo_indica_vivo(respuestas):
    comprobar_vivo(respuestas[0])


@then(parsers.parse("al menos {minimo:d} respuestas llegan en menos de {limite:d} ms"))
def respuestas_rapidas(mediciones, minimo, limite):
    # Una respuesta rápida pero fallida no cuenta.
    rapidas = 0
    for respuesta, milisegundos in mediciones:
        comprobar_vivo(respuesta)
        rapidas += milisegundos < limite
    assert rapidas >= minimo, f"Solo {rapidas} en menos de {limite} ms"


@then(parsers.parse("el sistema responde con éxito en las {veces:d} consultas"))
def responde_con_exito_siempre(respuestas, veces):
    assert len(respuestas) == veces
    for respuesta in respuestas:
        comprobar_vivo(respuesta)


@then("el sistema no responde con éxito")
def no_responde_con_exito(respuestas):
    assert not any(respuesta.is_success for respuesta in respuestas)


@then('la respuesta contiene solo el estado "vivo" y ningún otro dato')
def respuesta_opaca(respuestas):
    assert len(respuestas) == 1
    respuesta = respuestas[0]
    comprobar_vivo(respuesta)
    assert set(respuesta.headers) <= CABECERAS_DE_TRANSPORTE
    # Sin versión en la cabecera que añade el servidor.
    assert respuesta.headers.get("server", "uvicorn") == "uvicorn"


@then("el sistema responde con éxito indicando que el proceso está vivo")
def responde_vivo(respuestas):
    assert len(respuestas) == 1
    comprobar_vivo(respuestas[0])


@then("el proceso sigue en ejecución")
def proceso_sigue(servicio):
    assert servicio.en_ejecucion()


@then("el estado del servicio no cambia por las consultas")
def estado_sin_cambios(servicio, respuestas):
    # Desde fuera: la primera, las 1000 y una posterior responden lo mismo.
    assert len(respuestas) == 1000
    for respuesta in [*respuestas, servicio.consultar()]:
        comprobar_vivo(respuesta)
        assert "set-cookie" not in respuesta.headers
