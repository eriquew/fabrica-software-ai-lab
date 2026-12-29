"""Adaptador de entrada HTTP: ruta de vida `GET /health` (SPEC-014)."""

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict

from modulos.operacion_servicio.aplicacion.comprobar_vida import comprobarVida
from modulos.operacion_servicio.dominio.puerto_vida import EstadoVida


class RespuestaVida(BaseModel):
    """Respuesta opaca (RF-05): solo el estado, sin ningún otro dato."""

    model_config = ConfigDict(extra="forbid")

    estado: EstadoVida


router = APIRouter()


@router.get("/health", operation_id="consultarVida")
def consultar_vida() -> RespuestaVida:
    """Sin autenticación (RF-01)."""
    return RespuestaVida(estado=comprobarVida())
