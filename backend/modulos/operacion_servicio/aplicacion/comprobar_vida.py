"""Caso de uso: comprobar la vida del servicio (implementa `PuertoVida`)."""

from modulos.operacion_servicio.dominio.puerto_vida import EstadoVida


def comprobarVida() -> EstadoVida:
    """Si este código se ejecuta, el proceso está vivo."""
    return EstadoVida.VIVO
