"""Regla hexagonal: el dominio no importa infraestructura, base de datos ni red.

La regla vive en `[tool.importlinter]` de `pyproject.toml` (ADR 0003).
"""

import shutil
import subprocess
import sysconfig
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[2]
LINT_IMPORTS = Path(sysconfig.get_path("scripts")) / "lint-imports"


def _comprobar_reglas(raiz: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(LINT_IMPORTS), "--no-cache"],
        cwd=raiz,
        capture_output=True,
        text=True,
        check=False,
    )


def test_el_dominio_cumple_la_regla_hexagonal():
    resultado = _comprobar_reglas(BACKEND)

    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
    assert "1 kept, 0 broken" in resultado.stdout


@pytest.mark.parametrize(
    "importacion",
    [
        "from fastapi import APIRouter",
        "import sqlite3",
        "import socket",
        "from modulos.operacion_servicio.adaptadores import api",
    ],
    ids=["framework", "base_de_datos", "red", "adaptador"],
)
def test_la_regla_rechaza_un_dominio_que_importa_infraestructura(tmp_path, importacion):
    shutil.copy(BACKEND / "pyproject.toml", tmp_path)
    shutil.copytree(
        BACKEND / "modulos",
        tmp_path / "modulos",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    dominio = tmp_path / "modulos" / "operacion_servicio" / "dominio"
    (dominio / "violacion.py").write_text(f"{importacion}\n", encoding="utf-8")

    resultado = _comprobar_reglas(tmp_path)

    assert resultado.returncode != 0, resultado.stdout + resultado.stderr
    assert "0 kept, 1 broken" in resultado.stdout
    assert "modulos.operacion_servicio.dominio.violacion" in resultado.stdout
