"""Rendimiento de la ruta de vida `GET /health` (SPEC-014, RNF-01).

Mide en proceso, con TestClient: no incluye la latencia de red.
"""

from time import perf_counter

from fastapi.testclient import TestClient
from main import crear_app

CONSULTAS = 100
MINIMO_DENTRO_DEL_UMBRAL = 95
UMBRAL_SEGUNDOS = 0.200


def test_rnf01_rf02_al_menos_95_de_100_consultas_responden_en_menos_de_200_ms():
    duraciones = []

    with TestClient(crear_app()) as cliente:
        for _ in range(CONSULTAS):
            inicio = perf_counter()
            respuesta = cliente.get("/health")
            duraciones.append(perf_counter() - inicio)

            assert respuesta.status_code == 200
            assert respuesta.json() == {"estado": "vivo"}

    dentro_del_umbral = sum(duracion < UMBRAL_SEGUNDOS for duracion in duraciones)
    assert dentro_del_umbral >= MINIMO_DENTRO_DEL_UMBRAL, (
        f"{dentro_del_umbral} de {CONSULTAS} consultas bajo 200 ms; "
        f"la más lenta tardó {max(duraciones) * 1000:.1f} ms"
    )
