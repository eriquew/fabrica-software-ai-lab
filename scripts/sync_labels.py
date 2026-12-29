# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Crea o actualiza las etiquetas del repo a partir de .github/labels.yml.

Uso (requiere gh autenticado):
  uv run scripts/sync_labels.py              # repo del directorio actual
  uv run scripts/sync_labels.py dueño/repo   # otro repo (por ejemplo, uno creado desde la plantilla)

Nunca borra etiquetas: las que no están en el archivo se dejan como están.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

RAIZ = Path(__file__).resolve().parent.parent


def gh(*args: str) -> str:
    return subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True
    ).stdout


def repo_actual() -> str:
    return gh(
        "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"
    ).strip()


def main() -> int:
    repo = sys.argv[1] if len(sys.argv) > 1 else repo_actual()
    deseadas = yaml.safe_load(
        (RAIZ / ".github" / "labels.yml").read_text(encoding="utf-8")
    )
    existentes = {
        e["name"].lower(): e
        for e in json.loads(gh("api", f"repos/{repo}/labels?per_page=100"))
    }
    creadas = actualizadas = 0
    for etiqueta in deseadas:
        campos = [
            "-f",
            f"color={etiqueta['color']}",
            "-f",
            f"description={etiqueta['description']}",
        ]
        actual = existentes.get(etiqueta["name"].lower())
        if actual is None:
            gh(
                "api",
                "-X",
                "POST",
                f"repos/{repo}/labels",
                "-f",
                f"name={etiqueta['name']}",
                *campos,
            )
            creadas += 1
        elif (
            actual["color"].lower() != etiqueta["color"].lower()
            or actual["description"] != etiqueta["description"]
        ):
            gh(
                "api",
                "-X",
                "PATCH",
                f"repos/{repo}/labels/{quote(actual['name'], safe='')}",
                *campos,
            )
            actualizadas += 1
    print(
        f"{repo}: {creadas} creadas, {actualizadas} actualizadas, {len(deseadas)} en total."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
