"""Pruebas del orquestador de código (scripts/orquestador_codigo.py)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import orquestador_codigo as oc
import orquestador_intake as oi

DEV = "desarrollador"
SONNET = "openrouter/anthropic/claude-sonnet-5.6"
PROYECTO = """[project]
name = "backend"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = ["fastapi"]
[dependency-groups]
dev = ["pytest"]
[tool.uv]
package = false
exclude-newer = "7 days"
"""


@pytest.mark.parametrize(
    ("comentario", "esperado"),
    [
        ("/construir T1", ("construir", "T1", "")),
        ("/construir T2 sin base de datos", ("construir", "T2", "sin base de datos")),
        ("/corregir codigo usa otro nombre", ("corregir", "", "usa otro nombre")),
    ],
)
def test_comandos(comentario, esperado):
    assert oc.leer_comando(comentario) == esperado


@pytest.mark.parametrize(
    "comentario", ["/construir", "/construir todo", "/corregir codigo"]
)
def test_comandos_invalidos(comentario):
    with pytest.raises(ValueError, match="no entendí"):
        oc.leer_comando(comentario)


def test_el_responsable_elige_el_modelo():
    assert oc.elegir_modelo("con sonnet sin caché") == (SONNET, "sin caché")
    assert oc.elegir_modelo("Con Sonnet") == (SONNET, "")
    # Si no nombra una opción conocida, el texto son decisiones y el modelo se pregunta.
    assert oc.elegir_modelo("con pruebas claras") == ("", "con pruebas claras")
    assert oc.elegir_modelo("") == ("", "")
    pregunta = oc.preguntar_modelo("/construir T2", "construyo T2")
    for nombre, opcion in oc.leer_opciones().items():
        assert f"/construir T2 con {nombre}`" in pregunta
        assert oi.validar_modelo(opcion["modelo"], permite_pago=True)


def test_tarea_del_plan():
    rol, plan, linea = oc.leer_tarea(14, "T1")
    assert rol == DEV
    assert plan.startswith("docs/architecture/PLAN-014") and "pyproject.toml" in linea
    assert oc.leer_tarea(14, "T6")[0] == "qa"
    with pytest.raises(ValueError, match="no tiene la tarea"):
        oc.leer_tarea(14, "T99")


def test_cada_modelo_elegido_tiene_su_rama():
    assert oc.nombre_rama(DEV, 14, "T1", "") == "agent/desarrollador/14-t1"
    assert oc.nombre_rama("qa", 14, "T1", SONNET).endswith("/14-t1-claude-sonnet-5-6")


@pytest.mark.parametrize(
    "ruta",
    [
        "backend/../AGENTS.md",
        "backend/conftest.sh",
        "backend/.env",
        "backend/app/.oculto/x.py",
        "scripts/x.py",
        "backend/setup.cfg",
    ],
)
def test_archivo_fuera_de_lo_permitido(ruta):
    with pytest.raises(ValueError, match="no permitido"):
        oc.validar_archivos(DEV, {"backend/app/main.py": "x = 1", ruta: "x"})


def test_archivos_validos_y_secretos():
    oc.validar_archivos(
        DEV, {"backend/app/__init__.py": "", "backend/pyproject.toml": "x"}
    )
    with pytest.raises(ValueError, match="secreto"):
        oc.validar_archivos(DEV, {"backend/app/main.py": "k = 'sk-or-v1-abc'"})
    with pytest.raises(ValueError, match="ningún archivo"):
        oc.validar_archivos(DEV, {oc.CANDADO: ""})


def test_lockfile_solo_de_pypi():
    bueno = 'source = { registry = "https://pypi.org/simple" }'
    oc.validar_archivos(DEV, {"backend/a.py": "", oc.CANDADO: bueno})
    malo = 'source = { registry = "https://malo.example/simple" }'
    with pytest.raises(ValueError, match="no es PyPI"):
        oc.validar_archivos(DEV, {"backend/a.py": "", oc.CANDADO: malo})


@pytest.mark.parametrize(
    "texto",
    [
        "import x  # noqa",
        "a = b  # type: ignore",
        "@pytest.mark.skip",
        "pytest.skip('x')",
    ],
)
def test_no_se_silencian_revisiones(texto):
    with pytest.raises(ValueError, match="silencia"):
        oc.revisar_estilo({"backend/app/main.py": texto})


@pytest.mark.parametrize(
    ("viejo", "nuevo", "error"),
    [
        ('"fastapi"', '"requests"', "no aprobada"),
        ('"fastapi"', '"fastapi @ https://malo.example/f.whl"', "no aprobada"),
        ("package = false", 'package = false\nindex-url = "https://x"', "tool.uv"),
        ('exclude-newer = "7 days"', "", "7 days"),
        ("[project]", '[build-system]\nrequires = ["x"]\n[project]', "build-system"),
        ("[tool.uv]", "[tool.ruff]\nline-length = 1\n[tool.uv]", "Ruff"),
        ("[project]", "[project", "no es válido"),
    ],
)
def test_proyecto_no_descarga_nada_sin_aprobar(
    tmp_path, monkeypatch, viejo, nuevo, error
):
    (tmp_path / "backend").mkdir()
    archivo = tmp_path / "backend" / "pyproject.toml"
    monkeypatch.setattr(oc, "dependencias_aprobadas", lambda: ["fastapi", "pytest"])
    monkeypatch.setattr(oc, "RAIZ", tmp_path)
    archivo.write_text(PROYECTO, "utf-8")
    oc.revisar_proyecto()
    archivo.write_text(PROYECTO.replace(viejo, nuevo), "utf-8")
    with pytest.raises(ValueError, match=error):
        oc.revisar_proyecto()


def test_modelo_de_pago_solo_aprobado_y_solo_para_codigo():
    assert oi.validar_modelo(SONNET, permite_pago=True) == SONNET
    with pytest.raises(ValueError):
        oi.validar_modelo(SONNET)
    with pytest.raises(ValueError):
        oi.validar_modelo("openrouter/openai/gpt-carisimo", permite_pago=True)
    cuerpo = oi.config_opencode(SONNET, [])["providers"]["openrouter"]["models"]
    limite = cuerpo["anthropic/claude-sonnet-5.6"]["body"]["provider"]["max_price"]
    assert limite == {"prompt": 2.0, "completion": 10.0}


def paso(costo=0.0, **tokens):
    return json.dumps(
        {"type": "step_finish", "part": {"cost": costo, "tokens": tokens}}
    )


def test_costo_toma_el_mayor():
    precio = {"entrada": 2.0, "salida": 10.0, "cache": 0.1}
    linea = paso(0.0, input=1_000_000, output=50_000, reasoning=50_000)
    assert oc.costo_evento(linea, precio) == pytest.approx(3.0)
    assert oc.costo_evento(paso(5.0, input=1), precio) == 5.0
    assert oc.costo_evento("no es json", precio) == 0.0
    assert oc.costo_evento('{"type": "text"}', precio) == 0.0


def test_vigilar_detiene_al_llegar_al_tope(tmp_path, monkeypatch):
    detenido = []
    monkeypatch.setattr(oc.subprocess, "run", lambda orden, **_: detenido.append(orden))
    monkeypatch.setattr(oc, "tope", lambda: 1.0)
    (tmp_path / "modelo.txt").write_text(SONNET, "utf-8")
    monkeypatch.setattr(oc.sys, "stdin", [paso(0.6)])
    assert oc.vigilar(tmp_path) == 0 and not detenido
    # El segundo intento suma sobre el primero.
    monkeypatch.setattr(oc.sys, "stdin", [paso(0.6), paso(0.1)])
    assert oc.vigilar(tmp_path) == 3 and len(detenido) == 1
    assert "tope" in oc.motivo(tmp_path)


def test_qa_solo_escribe_pruebas_de_aceptacion():
    prueba = "tests/acceptance/operacion_servicio/test_vida.py"
    oc.validar_archivos("qa", {prueba: "x = 1"})
    for ruta in ("backend/main.py", "features/a/b.feature", oc.CANDADO, "tests/a.py"):
        with pytest.raises(ValueError, match="no permitido"):
            oc.validar_archivos("qa", {prueba: "x = 1", ruta: "x"})


def test_qa_enlaza_los_escenarios_y_no_importa_el_backend():
    bien = 'scenarios(str(RAIZ / "ruta-de-vida.feature"))\n'
    oc.revisar_escenarios(14, {"a.py": bien})
    with pytest.raises(ValueError, match="enlaza"):
        oc.revisar_escenarios(14, {"a.py": "def test_x(): ..."})
    with pytest.raises(ValueError, match="HTTP"):
        oc.revisar_escenarios(14, {"a.py": bien + "from main import app"})


def simular_pytest(monkeypatch, tmp_path, normal, vacia):
    def contenedor(orden, red, donde="backend", app=None):
        salida = "" if red else (vacia if app else normal)
        falla = " failed" in salida
        return oc.subprocess.CompletedProcess(orden, int(falla), salida, "")

    monkeypatch.setattr(oc, "contenedor", contenedor)
    return oc.probar_escenarios(14, tmp_path)


def test_qa_exige_todos_los_escenarios_y_que_prueben_algo(monkeypatch, tmp_path):
    fallan = "FAILED t.py::test_a\n6 failed, 1 deselected in 2s"
    resultado = simular_pytest(monkeypatch, tmp_path, "7 passed in 4s", fallan)
    assert resultado.startswith("7 escenarios")
    with pytest.raises(ValueError, match="tiene 7 escenarios"):
        simular_pytest(monkeypatch, tmp_path, "6 passed in 4s", fallan)
    debil = "PASSED t.py::test_debil\n1 passed, 5 failed in 2s"
    with pytest.raises(ValueError, match="test_debil"):
        simular_pytest(monkeypatch, tmp_path, "7 passed in 4s", debil)
    with pytest.raises(ValueError, match="app vacía"):
        simular_pytest(monkeypatch, tmp_path, "7 passed in 4s", "error interno")


def test_el_pedido_de_cada_rol():
    ctx = {"issue": 14, "tarea": "T6", "linea": "x", "plan": "p", "correccion": ""}
    ctx |= {"notas": "", "rol": "qa"}
    assert "ruta-de-vida.feature" in oc.armar_pedido(ctx)
    assert "uv.lock" in oc.armar_pedido(ctx | {"rol": DEV})
