#!/usr/bin/env bash
set -euo pipefail

export PATH="$HOME/.local/bin:$PATH"

echo "=== [1/5] Gitleaks (Detección de secretos) ==="
pre-commit run gitleaks --all-files

echo "=== [2/5] Ruff (Lint & Format Python) ==="
if find . -name "*.py" -not -path "./.git/*" -not -path "*/.venv/*" | grep -q .; then
  uvx ruff@0.17.8 check .
  uvx ruff@0.17.8 format --check .
else
  echo "Sin archivos .py aún; Ruff omitido correctamente."
fi

echo "=== [3/5] Gobernanza (roles y scripts de la fábrica) ==="
uv run scripts/gen_agents.py --validar
uv run --no-project --with pytest==8.4.2 --with pyyaml --with gherkin-official==43.1.1 --with openapi-spec-validator==0.9.0 pytest -q scripts/tests

echo "=== [4/5] Semgrep CE (SAST) ==="
if command -v semgrep >/dev/null 2>&1; then
  semgrep scan --config p/default --config p/owasp-top-ten --metrics=off --error --quiet .
else
  echo "Semgrep no está instalado (en Windows requiere WSL o Docker); la CI lo ejecuta en cada PR."
fi

echo "=== [5/5] Pytest (Pruebas automatizadas) ==="
if [ -f backend/pyproject.toml ]; then
  uv run --locked --directory backend pytest
fi
if find tests -name "test_*.py" | grep -q .; then
  uv run --locked --project backend pytest --disable-warnings tests
else
  echo "Sin pruebas de aceptación aún; omitido correctamente."
fi
if find frontend -name "test_*.py" -not -path "*/node_modules/*" | grep -q .; then
  uv run --locked --project backend pytest --disable-warnings frontend
else
  echo "Sin pruebas de frontend aún; omitido correctamente."
fi

echo "=== PUERTA DETERMINÍSTICA: PASS ==="
