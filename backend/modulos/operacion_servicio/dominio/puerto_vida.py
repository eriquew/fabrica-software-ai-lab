"""Puerto de vida del servicio (SPEC-014)."""

from enum import Enum
from typing import Protocol


class EstadoVida(Enum):
    """Único estado observable: un proceso caído no responde (silencio, RF-04)."""

    VIVO = "vivo"


class PuertoVida(Protocol):
    """Comprobación de vida sin dependencias (RD-2) ni efectos (RD-3)."""

    def __call__(self) -> EstadoVida: ...
