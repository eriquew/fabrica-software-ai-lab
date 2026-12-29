"""Punto de entrada del monolito modular: compone la aplicación FastAPI."""

from fastapi import FastAPI
from modulos.operacion_servicio import public as operacion_servicio


def crear_app() -> FastAPI:
    """Crea la aplicación y monta los módulos por su interfaz pública."""
    aplicacion = FastAPI()
    aplicacion.include_router(operacion_servicio.router)
    return aplicacion


app = crear_app()
