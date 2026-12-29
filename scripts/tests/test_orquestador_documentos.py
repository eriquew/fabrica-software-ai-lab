"""Pruebas del orquestador de documentos (scripts/orquestador_documentos.py)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import orquestador_documentos as od

MOD = "modelador-dominio"
ESP = "especificador"
BASE = "docs/domain/prestamos/"
VALIDOS = {BASE + "glosario.md": "# Glosario", BASE + "event-storming.md": "# Eventos"}


def test_paquete_valido():
    od.validar_archivos(
        MOD, {**VALIDOS, BASE + "context-map.puml": "@startuml\na -> b\n@enduml"}
    )


@pytest.mark.parametrize(
    "ruta",
    [
        "backend/app.py",
        ".github/workflows/x.yml",
        "docs/domain/../../AGENTS.md",
        "docs/domain/prestamos/../../../x.md",
        BASE + "script.sh",
        BASE + "@equipo.md",
        "docs/domain/README.md",
    ],
)
def test_archivo_fuera_de_lo_permitido_se_rechaza(ruta):
    with pytest.raises(ValueError, match="no permitido"):
        od.validar_archivos(MOD, {**VALIDOS, ruta: "x"})


@pytest.mark.parametrize(
    "texto",
    [
        "![x](https://malo.example/?d=1)",
        "![x][ref]",
        "<img src=x>",
        "!includeurl https://malo.example/a.puml",
        "sk-or-v1-abc",
    ],
)
def test_contenido_remoto_o_secretos_se_rechazan(texto):
    with pytest.raises(ValueError):
        od.validar_archivos(MOD, {**VALIDOS, BASE + "agregados.md": texto})


def test_faltan_archivos_o_diagrama_incompleto():
    with pytest.raises(ValueError, match="ningún archivo"):
        od.validar_archivos(MOD, {})
    with pytest.raises(ValueError, match="obligatorio"):
        od.revisar_dominio({BASE + "glosario.md": "x"})
    for texto in ("@startuml", "@startdot\n@enddot", "@startuml\n@enduml\n@startdot"):
        with pytest.raises(ValueError, match="un solo diagrama"):
            od.validar_archivos(MOD, {**VALIDOS, BASE + "mapa.puml": texto})


def test_la_falla_del_diagrama_muestra_la_linea(monkeypatch):
    salida = subprocess.CompletedProcess([], 200, "ERROR\n1\nSyntax Error?\n", "")
    monkeypatch.setattr(od.subprocess, "run", lambda *a, **k: salida)
    with pytest.raises(ValueError, match="en la línea: rel a b"):
        od.revisar_diagramas({"m.puml": "@startuml\nrel a b\n@enduml"}, "p.jar")


def test_el_pedido_de_correccion_lleva_el_texto_del_responsable():
    issue = {"number": 7, "title": "T", "body": ""}
    assert "aprobado en G1" in od.armar_pedido(MOD, issue, [])
    pedido = od.armar_pedido(MOD, issue, [], "quita la tecnología")
    assert "quita la tecnología" in pedido
    assert "aprobado en G1" not in pedido


def test_el_rol_corre_sin_shell_y_solo_edita_su_carpeta():
    rol = od.rol_sin_shell(MOD)
    assert "action: shell" not in rol
    assert "docs/domain/**" in rol


def test_archivos_cambiados_rechaza_borrados_y_enlaces(tmp_path, monkeypatch):
    def git(*args):
        subprocess.run(["git", "-C", tmp_path, *args], check=True, capture_output=True)

    git("init")
    (tmp_path / "a.md").write_text("a")
    git("add", ".")
    git("-c", "user.name=x", "-c", "user.email=x@x", "commit", "-m", "x")
    monkeypatch.setattr(od, "RAIZ", tmp_path)
    (tmp_path / "ñ b.md").write_text("nuevo")
    assert od.archivos_cambiados() == {"ñ b.md": "nuevo"}
    (tmp_path / "enlace.md").symlink_to("/etc/passwd")
    with pytest.raises(ValueError):
        od.archivos_cambiados()
    (tmp_path / "enlace.md").unlink()
    (tmp_path / "a.md").unlink()
    with pytest.raises(ValueError):
        od.archivos_cambiados()


def test_publicar_valida_antes_de_llamar_a_github(tmp_path, monkeypatch):
    llamadas = []
    respuesta = {"sha": "s", "html_url": "https://github.com/a/b/pull/1"}
    monkeypatch.setattr(od, "gh", lambda r, c: llamadas.append((r, c)) or respuesta)
    monkeypatch.setenv("REPO", "a/b")
    (tmp_path / "resumen.md").write_text("### Dominio")
    (tmp_path / "archivos.json").write_text(json.dumps({"AGENTS.md": "x"}))
    with pytest.raises(ValueError):
        od.publicar(MOD, tmp_path, "7", "a" * 40)
    assert not llamadas
    (tmp_path / "archivos.json").write_text(json.dumps(VALIDOS))
    od.publicar(MOD, tmp_path, "7", "a" * 40)
    assert llamadas[2][1]["ref"] == "refs/heads/agent/modelador-dominio/7"


def test_actualizar_no_fuerza_la_rama(tmp_path, monkeypatch):
    llamadas = []
    monkeypatch.setattr(od, "gh", lambda *a: llamadas.append(a) or {"sha": "s"})
    monkeypatch.setenv("REPO", "a/b")
    (tmp_path / "archivos.json").write_text(json.dumps(VALIDOS))
    od.actualizar(MOD, tmp_path, "7", "a" * 40, "9")
    ruta, cuerpo, metodo = llamadas[2]
    assert ruta.endswith("refs/heads/agent/modelador-dominio/7")
    assert (metodo, cuerpo["force"]) == ("PATCH", False)


SPEC = """# SPEC-007
- **RF-01:** Cuando x, el sistema debe y.
- **RF-02:** Si z, entonces el sistema debe w.
Ver features/prestamos/devolver.feature
## 5. Fuera de Alcance
"""
FEATURE = """# language: es
Característica: Devolver
  @RF-01
  Escenario: A tiempo
    Dado que Ana tiene 1 libro
    Cuando lo devuelve
    Entonces queda con 0 libros
  @RF-02 @error
  Escenario: Libro ajeno
    Dado que Ana no tiene libros
    Cuando devuelve "Rayuela"
    Entonces se rechaza con "no prestado"
"""


def revisar_spec(raiz, monkeypatch, spec=SPEC, feature=FEATURE):
    monkeypatch.setattr(od, "RAIZ", raiz)
    (raiz / "docs/specs").mkdir(parents=True, exist_ok=True)
    (raiz / "features/prestamos").mkdir(parents=True, exist_ok=True)
    (raiz / "docs/specs/SPEC-007-devolver.md").write_text(spec)
    (raiz / "features/prestamos/devolver.feature").write_text(feature)
    od.revisar_spec(7)


def test_spec_completa(tmp_path, monkeypatch):
    revisar_spec(tmp_path, monkeypatch)


@pytest.mark.parametrize(
    ("cambio", "mensaje"),
    [
        ({"spec": SPEC.replace("Fuera de Alcance", "Otros")}, "Fuera de alcance"),
        ({"spec": SPEC + "RF-03"}, "sin escenario: RF-03"),
        ({"spec": SPEC.replace("RF-02", "RF 2")}, "no existen: RF-02"),
        ({"spec": SPEC.replace(".feature", "")}, "no enlaza"),
        ({"feature": FEATURE.replace(" @error", "")}, "@error"),
        ({"feature": FEATURE.replace("  @RF-01\n", "")}, "RF-01"),
        ({"feature": FEATURE.replace("    Cuando lo devuelve\n", "")}, "A tiempo"),
        ({"feature": FEATURE.replace("Característica", "Cosa")}, "Gherkin"),
        ({"feature": FEATURE.replace("# language: es", "")}, "language"),
    ],
)
def test_spec_incompleta_explica_que_falta(tmp_path, monkeypatch, cambio, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        revisar_spec(tmp_path, monkeypatch, **cambio)


def test_cada_rol_entrega_solo_sus_archivos():
    od.validar_archivos(ESP, {"docs/specs/SPEC-007-devolver.md": "x"})
    for rol, ruta in [
        (ESP, BASE + "glosario.md"),
        (ESP, "features/README.md"),
        (MOD, "docs/specs/SPEC-007-devolver.md"),
    ]:
        with pytest.raises(ValueError, match="no permitido"):
            od.validar_archivos(rol, {ruta: "x"})
    with pytest.raises(ValueError, match="no escribe documentos"):
        od.perfil("desarrollador")


def test_la_spec_marca_el_pr_como_listo_y_conserva_su_texto(tmp_path, monkeypatch):
    llamadas = []
    cuerpo = f"Etapas\n{od.AVISO_PENDIENTE}\nresumen del dominio"

    def gh(*args):
        llamadas.append(args)
        return {"sha": "s", "body": cuerpo}

    monkeypatch.setattr(od, "gh", gh)
    monkeypatch.setenv("REPO", "a/b")
    archivos = {"docs/specs/SPEC-007-devolver.md": "x"}
    (tmp_path / "archivos.json").write_text(json.dumps(archivos))
    od.actualizar(ESP, tmp_path, "7", "a" * 40, "9")
    ruta, cambios, metodo = llamadas[-1]
    assert (ruta, metodo) == ("repos/a/b/pulls/9", "PATCH")
    assert cambios["body"] == f"Etapas\n{od.AVISO_LISTO}\nresumen del dominio"


def test_las_decisiones_del_responsable_llegan_al_especificador():
    issue = {"number": 7, "title": "T", "body": ""}
    pedido = od.armar_pedido(ESP, issue, [], notas="menos de 200 ms")
    assert "menos de 200 ms" in pedido
    assert "SPEC-007-" in pedido


ARQ = "arquitecto"
PLAN = """# PLAN-007
RF-01 y RF-02 en el módulo préstamos. RNF-01 en el adaptador.
- [ ] **T1:** Caso de uso — *Cubre:* `RF-01`, `RF-02` — *Verificable:* `pytest`
"""
ADR = """# 0001. Lenguaje
- **Estado:** Propuesto
## Contexto y problema
x
## Opciones consideradas
1. Python
2. Go
3. Status quo
## Decisión
x
## Consecuencias
x
"""
API = """openapi: 3.1.0
info: {title: Prestamos, version: "1"}
paths:
  /prestamos:
    get:
      operationId: listar
      responses:
        200: {description: ok}
"""


def revisar_diseno(raiz, monkeypatch, plan=PLAN, adr=ADR, api=API, en_main=False):
    monkeypatch.setattr(od, "RAIZ", raiz)
    monkeypatch.setattr(od, "existe_en_main", lambda ruta: en_main)
    monkeypatch.setattr(od, "revisar_diagramas", lambda *a: None)
    monkeypatch.setenv("PLANTUML_JAR", "p.jar")
    diagrama = "@startuml\n!include <C4/C4_Context>\n@enduml"
    archivos = {
        "docs/architecture/PLAN-007-devolver.md": plan,
        "docs/architecture/c1-contexto.puml": diagrama,
        "docs/architecture/c2-contenedores.puml": diagrama,
        "docs/architecture/c3-componentes-prestamos.puml": diagrama,
        "docs/adr/0001-lenguaje.md": adr,
        "api/prestamos.yaml": api,
    }
    spec = {"docs/specs/SPEC-007-devolver.md": SPEC + "- **RNF-01:** rápido"}
    for ruta, texto in {**archivos, **spec}.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto)
    od.validar_archivos(ARQ, archivos)
    od.revisar_diseno(7, archivos)


def test_diseno_completo(tmp_path, monkeypatch):
    revisar_diseno(tmp_path, monkeypatch)


@pytest.mark.parametrize(
    ("cambio", "mensaje"),
    [
        ({"plan": PLAN.replace("RNF-01", "eso")}, "se resuelve: RNF-01"),
        ({"plan": PLAN + "RF-09"}, "no existen: RF-09"),
        ({"plan": PLAN.replace(", `RF-02`", "")}, "sin tarea: RF-02"),
        ({"plan": PLAN.replace("Verificable", "Prueba")}, "Verificable"),
        ({"adr": ADR.replace("Propuesto", "Aceptado")}, "Estado"),
        ({"adr": ADR.replace("Propuesto", "Propuesto | Aceptado")}, "Estado"),
        ({"adr": ADR.replace("2. Go\n", "")}, "2 opciones"),
        ({"adr": ADR.replace("## Consecuencias", "## Otros")}, "Consecuencias"),
        ({"en_main": True}, "ya está aprobado"),
        ({"api": API.replace("3.1.0", "3.0.3")}, "OpenAPI 3.1"),
        ({"api": API.replace("description: ok", "x: ok")}, "description"),
        ({"api": API.replace("{description: ok}", '{$ref: "x.yaml"}')}, "ref"),
        ({"api": "a: [1"}, "YAML"),
        ({"api": API + "tags: [{name: a}]\ndescription: del issue #7\n"}, "comillas"),
    ],
)
def test_diseno_incompleto_explica_que_falta(tmp_path, monkeypatch, cambio, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        revisar_diseno(tmp_path, monkeypatch, **cambio)


@pytest.mark.parametrize(
    "linea",
    [
        "!include /etc/passwd",
        "!include_once ../x.puml",
        "!include <C4/C4_Context> https://malo.example",
        "!import x.zip",
        '!$x = %getenv("HOME")',
        '!$x = %load_json("x.json")',
        '!$s = "img:x.png"',
    ],
)
def test_un_diagrama_no_lee_nada_externo(linea):
    ruta = "docs/architecture/c1-contexto.puml"
    with pytest.raises(ValueError, match="externo|remoto"):
        od.validar_archivos(ARQ, {ruta: f"@startuml\n{linea}\n@enduml"})


def test_el_arquitecto_corre_sin_shell_ni_web_y_abre_su_propio_pr(
    tmp_path, monkeypatch
):
    rol = od.rol_sin_shell(ARQ)
    assert "action: shell" not in rol
    assert "webfetch" not in rol
    with pytest.raises(ValueError, match="no permitido"):
        od.validar_archivos(ARQ, {"docs/adr/0000-plantilla.md": "x"})
    llamadas = []
    respuesta = {"sha": "s", "html_url": "https://github.com/a/b/pull/1"}
    monkeypatch.setattr(od, "gh", lambda r, c: llamadas.append((r, c)) or respuesta)
    monkeypatch.setenv("REPO", "a/b")
    (tmp_path / "resumen.md").write_text("### Diseño")
    (tmp_path / "archivos.json").write_text(json.dumps({"docs/adr/0001-x.md": ADR}))
    od.publicar(ARQ, tmp_path, "7", "a" * 40)
    assert llamadas[2][1]["ref"] == "refs/heads/agent/arquitecto/7"
    assert od.AVISO_DISENO in llamadas[3][1]["body"]


def test_el_pedido_del_arquitecto_nombra_su_plan_y_su_spec():
    issue = {"number": 7, "title": "T", "body": ""}
    pedido = od.armar_pedido(ARQ, issue, [], notas="usa Python")
    for texto in ("PLAN-007-", "SPEC-007-", "usa Python", "<C4/C4_Component>"):
        assert texto in pedido
    assert "{" not in pedido


def test_el_diseno_informa_todos_los_errores_a_la_vez(tmp_path, monkeypatch):
    with pytest.raises(ValueError) as error:
        revisar_diseno(
            tmp_path,
            monkeypatch,
            plan=PLAN.replace(", `RF-02`", "").replace("RNF-01", "eso"),
            adr=ADR.replace("Propuesto", "Aceptado"),
            api=API.replace("3.1.0", "3.0.3"),
        )
    for texto in ("sin tarea: RF-02", "RNF-01", "Estado", "OpenAPI 3.1"):
        assert texto in str(error.value)


def test_la_falla_de_un_c4_lista_macros_y_comillas_malas():
    texto = """!include <C4/C4_Component>
Component(a, "x")
Rel_D(a, b, "dice \\"vivo\\"")
Component_Interface(b, "y")
Puerto(c, "z")"""
    pistas = od.pistas_c4(texto)
    assert "no existen: Component_Interface, Puerto." in pistas
    assert "comillas escapadas" in pistas
    assert od.pistas_c4("a -> b") == ""
