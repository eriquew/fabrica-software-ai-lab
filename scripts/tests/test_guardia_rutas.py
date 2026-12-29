"""Pruebas de la guardia de rutas (scripts/guardia_rutas.py)."""

import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from guardia_rutas import permitido, revisar


def test_rama_que_no_es_de_agente_no_aplica():
    assert revisar("chore/lo-que-sea", [".github/workflows/x.yml"]) == []


def test_modelador_dentro_de_su_ruta_pasa():
    assert revisar("agent/modelador-dominio/14", ["docs/domain/glosario.md"]) == []


def test_modelador_fuera_de_su_ruta_falla():
    errores = revisar(
        "agent/modelador-dominio/14", ["docs/domain/glosario.md", "backend/app.py"]
    )
    assert errores
    assert any("backend/app.py" in e for e in errores)
    assert not any("glosario" in e for e in errores)


def test_el_especificador_comparte_la_rama_del_modelador():
    spec = ["docs/specs/SPEC-014-x.md", "features/x/y.feature"]
    assert revisar("agent/modelador-dominio/14", spec) == []
    assert revisar("agent/especificador/14", ["docs/domain/x.md"])


def test_rol_de_solo_lectura_no_puede_escribir_nada():
    assert revisar("agent/revisor-codigo/14", ["docs/notas.md"])


def test_rol_inexistente_falla():
    assert revisar("agent/hacker/14", ["docs/domain/x.md"])


def test_rama_sin_issue_falla():
    assert revisar("agent/modelador-dominio", ["docs/domain/x.md"])


def test_plantilla_no_es_un_rol_valido():
    assert revisar("agent/_plantilla/14", ["docs/x.md"])


def test_ningun_agente_toca_la_fuente_de_roles():
    assert revisar("agent/ingeniero-plataforma/1", [".agents/desarrollador.md"])


def test_ruta_de_archivo_exacta_no_abre_prefijos():
    assert permitido("AGENTS.md", ["AGENTS.md"])
    assert not permitido("AGENTS.md.bak", ["AGENTS.md"])


def test_carpeta_no_abre_carpetas_hermanas():
    assert not permitido("docs/domain-evil/x.md", ["docs/domain/"])


def test_la_proteccion_de_main_exige_los_jobs_de_la_ci():
    github = Path(__file__).parents[2] / ".github"
    ci = yaml.safe_load((github / "workflows/ci-devsecops.yml").read_text("utf-8"))
    ruleset = json.loads((github / "ruleset-main.json").read_text("utf-8"))
    reglas = {r["type"]: r.get("parameters", {}) for r in ruleset["rules"]}
    exigidos = reglas["required_status_checks"]["required_status_checks"]
    assert {c["context"] for c in exigidos} == {j["name"] for j in ci["jobs"].values()}
