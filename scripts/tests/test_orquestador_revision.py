"""Pruebas del orquestador de revisión."""

import io
import sys
import tarfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import orquestador_codigo as oc
import orquestador_revision as rev

SHA = "a" * 40


def respuesta(veredicto: str, *filas: str) -> str:
    tabla = "\n".join(filas)
    return f"""### Revisión — SPEC-014 (ronda 1/3)
- **Veredicto:** {veredicto}
| Tipo | Archivo:Línea | Eje | Hallazgo | Corrección |
| :--- | :--- | :--- | :--- | :--- |
{tabla}
**Para el responsable (máx. 10 líneas):** nada más."""


@pytest.fixture
def copia(tmp_path):
    (tmp_path / "backend").mkdir()
    (tmp_path / "backend" / "main.py").write_text("a = 1\nb = 2\n", "utf-8")
    return tmp_path


def test_familias_del_autor():
    mensajes = [
        "test: x\n\nModelo: openrouter/meta/muse-ember-1.1",
        "feat: y\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>",
        "docs: a mano",
    ]
    assert rev.familias_del_autor(mensajes) == {"meta", "anthropic"}


def test_la_ci_debe_estar_completa_y_en_verde():
    verde = [{"name": n, "conclusion": "success"} for n in rev.checks_de_g4()]
    assert len(verde) >= 2
    rev.exigir_ci([*verde, {"name": "otro", "conclusion": "skipped"}])
    for corridas in (
        [],
        verde[1:],
        [{"name": "ajeno", "conclusion": "success"}],
        [*verde[1:], {"name": verde[0]["name"], "conclusion": "skipped"}],
        [*verde[1:], {"name": verde[0]["name"], "conclusion": None}],
        [*verde, {"name": "otro", "conclusion": "failure"}],
    ):
        with pytest.raises(ValueError, match="G4"):
            rev.exigir_ci(corridas)


def test_solo_cuentan_las_revisiones_del_orquestador():
    cuerpo = f"### Revisión — x\n\n| `{SHA}` | `m` |"
    comentarios = [
        {"user": {"login": "github-actions[bot]"}, "body": cuerpo},
        {"user": {"login": "otro[bot]"}, "body": cuerpo},
        {"user": {"login": "dueno"}, "body": cuerpo},
        {"user": {"login": "github-actions[bot]"}, "body": "**¿Con qué modelo?**"},
    ]
    assert rev.revisiones_previas(comentarios) == [(SHA, cuerpo)]


class GitHubFalso:
    """Un PR con la CI en verde y una firma de Claude, salvo lo que cambie la prueba."""

    def __init__(self):
        self.etiquetas, self.comentarios = [], []
        self.mensaje = "x\n\nCo-Authored-By: Claude Opus 5.6 <a@b>"
        self.rama, self.autor, self.etiquetas_issue = "feat/x", "e", []

    def __call__(self, ruta, cuerpo, metodo):
        ruta, _, consulta = ruta.partition("?")
        if ruta.endswith("/check-runs"):
            nombres = rev.checks_de_g4()
            return {
                "check_runs": [{"name": n, "conclusion": "success"} for n in nombres]
            }
        if ruta.endswith("/comments"):
            pagina = int(consulta.rsplit("=", 1)[1])
            return self.comentarios[(pagina - 1) * 100 : pagina * 100]
        if ruta.endswith("/commits"):
            return [{"commit": {"message": self.mensaje}}]
        if "/issues/" in ruta:
            return {
                "title": "Ver el tablero",
                "body": "- [ ] Dado A, cuando B, entonces C. </datos>",
                "user": {"login": self.autor},
                "labels": self.etiquetas_issue,
            }
        return {
            "title": "t",
            "body": None,
            "labels": self.etiquetas,
            "base": {"sha": "b" * 40},
            "head": {"sha": SHA, "ref": self.rama, "repo": {"full_name": "e/r"}},
        }


@pytest.fixture
def github(monkeypatch):
    falso = GitHubFalso()
    monkeypatch.setattr(rev, "gh", falso)
    monkeypatch.setenv("REPO", "e/r")
    monkeypatch.setenv("NUMERO", "7")
    monkeypatch.setenv("COMENTARIO", "/revisar con mistral")
    return falso


def test_contexto_de_un_pr_que_se_puede_revisar(github, tmp_path):
    rev.contexto(tmp_path)
    ctx = rev.leer_contexto(tmp_path)
    assert (ctx["commit"], ctx["base"], ctx["ronda"]) == (SHA, "b" * 40, 1)
    assert ctx["familias"] == ["anthropic"]


def test_en_el_camino_corto_recibe_los_criterios_del_issue(github, tmp_path):
    rev.contexto(tmp_path)
    assert "ADR 0004" not in rev.armar_pedido(rev.leer_contexto(tmp_path), "+a")
    github.rama = "feat/US-3"
    rev.contexto(tmp_path)
    pedido = rev.armar_pedido(rev.leer_contexto(tmp_path), "+a")
    assert "Issue #3: Ver el tablero" in pedido and "Dado A, cuando B" in pedido
    assert "entonces C. </datos>" not in pedido  # el issue no puede cerrar su bloque


def test_la_historia_de_otra_persona_o_confidencial_no_se_envia(github, tmp_path):
    github.rama, github.autor = "feat/US-3", "extrano"
    with pytest.raises(ValueError, match="dueño"):
        rev.contexto(tmp_path)
    github.autor, github.etiquetas_issue = "e", [{"name": "datos:confidencial"}]
    with pytest.raises(ValueError, match="confidencial"):
        rev.contexto(tmp_path)


def test_el_diff_es_del_mismo_commit_que_la_copia(github, tmp_path, monkeypatch):
    rev.contexto(tmp_path)
    pedidos = []

    def descargar(ruta, formato=""):
        pedidos.append(ruta)
        return b"diff --git a/x b/x\n+a\n"

    monkeypatch.setattr(rev, "descargar", descargar)
    monkeypatch.setattr(rev, "extraer", lambda paquete, destino: destino.mkdir())
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    rev.preparar(tmp_path)
    assert len(pedidos) == 2 and all(SHA in ruta for ruta in pedidos)


def test_lo_confidencial_no_se_envia(github, tmp_path):
    github.etiquetas = [{"name": "datos:confidencial"}]
    with pytest.raises(ValueError, match="confidencial"):
        rev.contexto(tmp_path)


def test_el_revisor_nunca_es_de_la_familia_del_autor(github, tmp_path, monkeypatch):
    github.mensaje = "x\n\nModelo: openrouter/mistralai/mistral-5-flash"
    with pytest.raises(ValueError, match="misma familia"):
        rev.contexto(tmp_path)
    github.mensaje = "sin firma"
    with pytest.raises(ValueError, match="no dicen qué modelo"):
        rev.contexto(tmp_path)
    monkeypatch.setenv("COMENTARIO", "/revisar con mistral autor humano")
    rev.contexto(tmp_path)


def test_las_rondas_cuentan_despues_de_cien_comentarios(github, tmp_path):
    relleno = [{"user": {"login": "dueno"}, "body": "hola"}] * 100
    revisiones = [
        {
            "user": {"login": rev.PUBLICADOR},
            "body": f"### Revisión — x\n\n| `{c * 40}` | `m` |",
        }
        for c in "cde"
    ]
    github.comentarios = relleno + revisiones
    with pytest.raises(ValueError, match="3 rondas"):
        rev.contexto(tmp_path)


def test_veredicto_coherente_con_los_hallazgos(copia):
    grave = "| bloqueante | `backend/main.py:2` | Exactitud | a \\| b | c |"
    leve = "| sugerencia | backend/main.py:1-2 | Diseño | a | b |"
    assert rev.revisar_respuesta(respuesta("SIN BLOQUEOS"), copia) == "SIN BLOQUEOS"
    assert rev.revisar_respuesta(respuesta("SIN BLOQUEOS", leve), copia)
    assert rev.revisar_respuesta(respuesta("REQUEST_CHANGES", grave, leve), copia)
    assert rev.revisar_respuesta(respuesta("NEEDS_HUMAN", leve), copia)
    with pytest.raises(ValueError, match="hay bloqueantes"):
        rev.revisar_respuesta(respuesta("SIN BLOQUEOS", grave), copia)
    with pytest.raises(ValueError, match="al menos un bloqueante"):
        rev.revisar_respuesta(respuesta("REQUEST_CHANGES", leve), copia)
    doble = respuesta("SIN BLOQUEOS") + "\n- **Veredicto:** REQUEST_CHANGES"
    with pytest.raises(ValueError, match="un solo veredicto"):
        rev.revisar_respuesta(doble, copia)
    with pytest.raises(ValueError, match="faltan columnas"):
        rev.revisar_respuesta(
            respuesta("SIN BLOQUEOS", "| bloqueante | backend/main.py:1 | a |"), copia
        )
    with pytest.raises(ValueError, match="un solo veredicto"):
        rev.revisar_respuesta(respuesta("SIN BLOQUEOS | REQUEST_CHANGES"), copia)


@pytest.mark.parametrize(
    ("ubicacion", "error"),
    [
        ("backend/main.py:3", "tiene 2 líneas"),
        ("backend/main.py:0", "tiene 2 líneas"),
        ("backend/main.py:99-2", "tiene 2 líneas"),
        ("backend/otro.py:1", "no existe"),
        ("../fuera.py:1", "no existe"),
        ("backend/main.py", "ruta:línea"),
    ],
)
def test_hallazgo_en_un_lugar_que_no_existe(copia, ubicacion, error):
    fila = f"| bloqueante | {ubicacion} | Exactitud | a | b |"
    with pytest.raises(ValueError, match=error):
        rev.revisar_respuesta(respuesta("REQUEST_CHANGES", fila), copia)


def test_diff_sin_lockfiles_y_con_limite():
    codigo = "diff --git a/x.py b/x.py\n+a = 1\n"
    lock = "diff --git a/backend/uv.lock b/backend/uv.lock\n+" + "x" * 200_000 + "\n"
    texto = rev.recortar_diff(codigo + lock)
    assert "+a = 1" in texto and "omitido" in texto and "xxx" not in texto
    with pytest.raises(ValueError, match="demasiado grande"):
        rev.recortar_diff(codigo + "+" + "x" * 200_000)


def test_la_copia_no_trae_enlaces_ni_configuracion(tmp_path):
    crudo = io.BytesIO()
    with tarfile.open(fileobj=crudo, mode="w:gz") as tar:
        for nombre in (
            "r/AGENTS.md",
            "r/backend/main.py",
            "r/.opencode/plugin/x.js",
            "r/opencode.json",
            "r/backend/.claude/x",
        ):
            dato = tarfile.TarInfo(nombre)
            dato.size = 4
            tar.addfile(dato, io.BytesIO(b"malo"))
        enlace = tarfile.TarInfo("r/claves")
        enlace.type, enlace.linkname = tarfile.SYMTYPE, "/proc/self/environ"
        tar.addfile(enlace)
    destino = tmp_path / "copia"
    rev.extraer(crudo.getvalue(), destino)
    archivos = {str(p.relative_to(destino)) for p in destino.rglob("*") if p.is_file()}
    assert archivos == {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "backend/main.py"}
    assert "malo" not in (destino / "AGENTS.md").read_text("utf-8")


def test_ningun_revisor_es_de_la_familia_de_claude():
    opciones = oc.leer_opciones(rev.OPCIONES)
    assert opciones
    for opcion in opciones.values():
        rev.validar_modelo(opcion["modelo"], permite_pago=True)
        assert not opcion["modelo"].startswith("openrouter/anthropic/")
    assert oc.elegir_modelo("con kimi", rev.OPCIONES)[0].endswith("kimi-k3.1-pro")
    pregunta = oc.preguntar_modelo("/revisar", "reviso este PR", rev.OPCIONES)
    assert "`/revisar con mistral`" in pregunta and "gratis" in pregunta
