"""Pruebas de la vista del tablero (US-3)."""

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

PAGINA = Path(__file__).resolve().parents[1] / "src" / "index.html"

COLUMNAS_ESPERADAS = [
    "Backlog",
    "Historia",
    "En construcción",
    "Revisión",
    "Hecho",
]

HISTORIAS_FICTICIAS = 8

# La regla del plan: la etiqueta de etapa manda, Backlog si no tiene ninguna
# y Hecho si la historia está cerrada.
COLUMNA_POR_ETAPA = {
    "stage:spec": "Historia",
    "stage:construccion": "En construcción",
    "stage:verificacion": "Revisión",
}
COLUMNA_SIN_ETAPA = "Backlog"
COLUMNA_DE_CERRADAS = "Hecho"
ESTADO_CERRADO = "closed"
AVISO_SIN_HISTORIAS = "No hay historias en este paso."


@dataclass
class Tarjeta:
    """Lo que una tarjeta muestra, más sus datos en atributos data-."""

    numero: str = ""
    titulo: str = ""
    etiquetas: tuple[str, ...] = ()
    estado: str = ""


@dataclass
class Columna:
    """Una columna del tablero con las tarjetas que contiene."""

    titulo: str = ""
    tarjetas: list[Tarjeta] = field(default_factory=list)
    aviso: str = ""


class LectorDelTablero(HTMLParser):
    """Lee la página como la vería alguien: columnas en orden y sus tarjetas."""

    def __init__(self) -> None:
        super().__init__()
        self.columnas: list[Columna] = []
        self._capturando: str | None = None

    def handle_starttag(self, tag: str, attrs: list) -> None:
        atributos = dict(attrs)
        clase = atributos.get("class") or ""
        if clase == "columna":
            self.columnas.append(Columna())
        elif clase == "tarjeta":
            etiquetas = atributos.get("data-etiquetas") or ""
            self.columnas[-1].tarjetas.append(
                Tarjeta(
                    etiquetas=tuple(
                        e.strip() for e in etiquetas.split(",") if e.strip()
                    ),
                    estado=atributos.get("data-estado") or "",
                )
            )
        elif tag == "h2":
            self._capturando = "columna"
        elif clase in ("numero", "titulo", "vacio"):
            self._capturando = clase

    def handle_endtag(self, tag: str) -> None:
        self._capturando = None

    def handle_data(self, data: str) -> None:
        if self._capturando == "columna":
            self.columnas[-1].titulo += data
        elif self._capturando == "numero":
            self.columnas[-1].tarjetas[-1].numero += data
        elif self._capturando == "titulo":
            self.columnas[-1].tarjetas[-1].titulo += data
        elif self._capturando == "vacio":
            self.columnas[-1].aviso += data


def leer_tablero() -> list[Columna]:
    lector = LectorDelTablero()
    lector.feed(PAGINA.read_text(encoding="utf-8"))
    for columna in lector.columnas:
        columna.titulo = columna.titulo.strip()
        columna.aviso = columna.aviso.strip()
        for tarjeta in columna.tarjetas:
            tarjeta.numero = tarjeta.numero.strip()
            tarjeta.titulo = tarjeta.titulo.strip()
    return lector.columnas


def todas_las_tarjetas() -> list[Tarjeta]:
    return [tarjeta for columna in leer_tablero() for tarjeta in columna.tarjetas]


def test_la_pagina_tiene_las_cinco_columnas_en_orden() -> None:
    assert [columna.titulo for columna in leer_tablero()] == COLUMNAS_ESPERADAS


def test_cada_tarjeta_muestra_numero_y_titulo() -> None:
    tarjetas = todas_las_tarjetas()
    assert len(tarjetas) == HISTORIAS_FICTICIAS
    for tarjeta in tarjetas:
        assert re.fullmatch(r"#\d+", tarjeta.numero), tarjeta
        assert tarjeta.titulo != "", tarjeta


def columna_que_le_toca(tarjeta: Tarjeta) -> str:
    if tarjeta.estado == ESTADO_CERRADO:
        return COLUMNA_DE_CERRADAS
    for etiqueta in tarjeta.etiquetas:
        if etiqueta in COLUMNA_POR_ETAPA:
            return COLUMNA_POR_ETAPA[etiqueta]
    return COLUMNA_SIN_ETAPA


def test_cada_tarjeta_aparece_en_una_sola_columna() -> None:
    columnas = leer_tablero()
    numeros = [tarjeta.numero for columna in columnas for tarjeta in columna.tarjetas]
    assert sorted(numeros) == sorted(set(numeros))
    for columna in columnas:
        for tarjeta in columna.tarjetas:
            assert columna_que_le_toca(tarjeta) == columna.titulo, tarjeta


def test_la_columna_sin_historias_muestra_su_aviso() -> None:
    columnas = leer_tablero()
    assert [c for c in columnas if not c.tarjetas], "ninguna columna quedó vacía"
    for columna in columnas:
        if columna.tarjetas:
            assert columna.aviso == "", columna.titulo
        else:
            assert columna.titulo != ""
            assert columna.aviso == AVISO_SIN_HISTORIAS, columna.titulo


ATRIBUTOS_QUE_PIDEN = (
    "src",
    "srcset",
    "href",
    "data",
    "poster",
    "action",
    "formaction",
    "background",
)
ETIQUETAS_QUE_PIDEN = (
    "script",
    "link",
    "iframe",
    "img",
    "source",
    "video",
    "audio",
    "embed",
    "object",
    "form",
    "track",
)
TEXTOS_QUE_PIDEN = ("http://", "https://", "@import", "url(")


class LectorDePeticiones(HTMLParser):
    """Busca todo lo que haría al navegador pedir algo fuera del archivo."""

    def __init__(self) -> None:
        super().__init__()
        self.hallazgos: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in ETIQUETAS_QUE_PIDEN:
            self.hallazgos.append(f"<{tag}>")
        for nombre, valor in attrs:
            if nombre in ATRIBUTOS_QUE_PIDEN:
                self.hallazgos.append(f"<{tag} {nombre}={valor}>")


def peticiones_de(texto: str) -> list[str]:
    lector = LectorDePeticiones()
    lector.feed(texto)
    return lector.hallazgos + [p for p in TEXTOS_QUE_PIDEN if p in texto]


def test_la_pagina_no_pide_nada_por_red() -> None:
    assert peticiones_de(PAGINA.read_text(encoding="utf-8")) == []
