# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Guardia de rutas: una rama de agente solo puede tocar las rutas de su rol.

Reemplaza a CODEOWNERS y a la protección de ramas, que GitHub Free no ofrece en
repos privados. Las rutas permitidas salen del campo `escribe` de .agents/<rol>.md,
así que hay una sola fuente de verdad.

Reglas:
  - Rama `agent/<rol>/<issue>`: cada archivo cambiado (creado, modificado, borrado
    o renombrado) debe estar dentro de `escribe` de ese rol. Rol desconocido = falla.
  - La rama del Modelador la comparte el Especificador (G2 aprueba dominio y spec juntos).
  - Cualquier otra rama (el responsable, Dependabot): no aplica.

Uso:
  uv run scripts/guardia_rutas.py <rama> <ref_base>
  ej.: uv run scripts/guardia_rutas.py agent/modelador-dominio/14 origin/main
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_agents import FUENTE, leer_rol

PREFIJO = "agent/"
# Ramas donde trabaja más de un rol, porque un mismo gate aprueba todo el PR. Quién toca
# cada archivo lo controla el orquestador al publicar (scripts/orquestador_documentos.py).
INVITADOS = {"modelador-dominio": ["especificador"]}


def permitido(archivo: str, rutas: list[str]) -> bool:
    # Una ruta que termina en "/" es una carpeta completa; si no, es un archivo exacto.
    return any(
        archivo.startswith(r) if r.endswith("/") else archivo == r for r in rutas
    )


def archivos_cambiados(base: str) -> list[str]:
    salida = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", f"{base}...HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [linea for linea in salida.splitlines() if linea]


def revisar(rama: str, archivos: list[str]) -> list[str]:
    """Devuelve la lista de errores; vacía si la rama cumple."""
    if not rama.startswith(PREFIJO):
        return []
    partes = rama.split("/")
    if len(partes) < 3 or not partes[1]:
        return [f"La rama '{rama}' no sigue el formato agent/<rol>/<issue>."]
    rol = partes[1]
    ruta_rol = FUENTE / f"{rol}.md"
    if rol.startswith("_") or not ruta_rol.is_file():
        return [f"El rol '{rol}' no existe en .agents/."]
    meta, _ = leer_rol(ruta_rol)
    rutas = list(meta["escribe"])
    for invitado in INVITADOS.get(rol, []):
        rutas += leer_rol(FUENTE / f"{invitado}.md")[0]["escribe"]
    fuera = [a for a in archivos if not permitido(a, rutas)]
    if not fuera:
        return []
    permitidas = ", ".join(rutas) if rutas else "ninguna (rol de solo lectura)"
    return [f"El rol '{rol}' solo puede escribir en: {permitidas}"] + [
        f"  fuera de su ruta: {a}" for a in fuera
    ]


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    rama, base = sys.argv[1], sys.argv[2]
    if not rama.startswith(PREFIJO):
        print(f"Rama '{rama}' no es de agente: la guardia no aplica.")
        return 0
    errores = revisar(rama, archivos_cambiados(base))
    if errores:
        print("GUARDIA DE RUTAS: FALLA")
        print("\n".join(errores))
        return 1
    print(f"GUARDIA DE RUTAS: OK ({rama})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
