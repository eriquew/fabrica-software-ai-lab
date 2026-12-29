# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Genera los agentes de cada motor a partir de la fuente única en .agents/.

Fuente:   .agents/<rol>.md  (frontmatter neutral + prompt en español)
Salidas:  .claude/agents/<rol>.md    (Claude Code)
          .opencode/agents/<rol>.md  (OpenCode)

Uso:
  uv run scripts/gen_agents.py           # valida los roles y regenera las salidas
  uv run scripts/gen_agents.py --check   # solo dice si las salidas locales están al día
  uv run scripts/gen_agents.py --validar # solo valida los roles, sin escribir (lo usa la CI)

Las salidas no se versionan (.gitignore): se generan tras clonar, tras editar un rol
y en el orquestador antes de cada ejecución. Cualquier cambio va en .agents/.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / ".agents"
SALIDAS = {
    "claude": RAIZ / ".claude" / "agents",
    "opencode": RAIZ / ".opencode" / "agents",
}
AVISO = "<!-- Generado por scripts/gen_agents.py desde .agents/{id}.md. No editar a mano. -->\n"

CAMPOS_OBLIGATORIOS = {
    "id",
    "nombre",
    "descripcion",
    "etapas",
    "gates",
    "nivel_modelo",
    "escribe",
    "herramientas",
    "comandos_permitidos",
    "pasos_max",
}
HERRAMIENTAS_VALIDAS = {"leer", "buscar", "editar", "shell", "web"}

# Herramientas neutrales -> herramientas de Claude Code
CLAUDE_TOOLS = {
    "leer": ["Read"],
    "buscar": ["Grep", "Glob"],
    "editar": ["Edit", "Write"],
    "shell": ["Bash"],
    "web": ["WebFetch"],
}


def leer_rol(ruta: Path) -> tuple[dict, str]:
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---\n"):
        raise ValueError(f"{ruta.name}: falta el frontmatter YAML")
    _, meta_txt, cuerpo = texto.split("---\n", 2)
    meta = yaml.safe_load(meta_txt) or {}
    faltan = CAMPOS_OBLIGATORIOS - meta.keys()
    if faltan:
        raise ValueError(f"{ruta.name}: faltan campos {sorted(faltan)}")
    if meta["id"] != ruta.stem:
        raise ValueError(
            f"{ruta.name}: id '{meta['id']}' no coincide con el nombre del archivo"
        )
    invalidas = set(meta["herramientas"]) - HERRAMIENTAS_VALIDAS
    if invalidas:
        raise ValueError(f"{ruta.name}: herramientas desconocidas {sorted(invalidas)}")
    if meta["escribe"] and "editar" not in meta["herramientas"]:
        raise ValueError(
            f"{ruta.name}: declara rutas en 'escribe' pero no tiene la herramienta 'editar'"
        )
    return meta, cuerpo.lstrip("\n")


def a_claude(meta: dict, cuerpo: str, modelos: dict) -> str:
    tools = [t for h in meta["herramientas"] for t in CLAUDE_TOOLS[h]]
    fm = {
        "name": meta["id"],
        "description": meta["descripcion"],
        "tools": ", ".join(tools),
        "model": modelos[meta["nivel_modelo"]]["claude"] or "inherit",
        "maxTurns": meta["pasos_max"],
    }
    return _componer(fm, meta["id"], cuerpo)


def a_opencode(meta: dict, cuerpo: str, modelos: dict) -> str:
    # La última regla que coincide gana. OpenCode permite todo por defecto, incluso leer
    # fuera del repo, así que primero se niega todo y luego se abre solo lo declarado.
    permisos = [{"action": "*", "resource": "*", "effect": "deny"}]
    if "leer" in meta["herramientas"]:
        permisos += [
            {"action": "read", "resource": "*", "effect": "allow"},
            {"action": "read", "resource": "*.env", "effect": "deny"},
            {"action": "read", "resource": "*.env.*", "effect": "deny"},
        ]
    if "buscar" in meta["herramientas"]:
        permisos += [
            {"action": accion, "resource": "*", "effect": "allow"}
            for accion in ("glob", "grep")
        ]
    # Nada fuera del repo: ahí está, por ejemplo, el entorno del proceso con sus claves.
    permisos.append({"action": "external_directory", "resource": "*", "effect": "deny"})
    # Una ruta que termina en "/" es una carpeta completa; si no, es un archivo exacto.
    permisos += [
        {
            "action": "edit",
            "resource": f"{ruta.rstrip('/')}/**" if ruta.endswith("/") else ruta,
            "effect": "allow",
        }
        for ruta in meta["escribe"]
    ]
    if "shell" in meta["herramientas"]:
        permisos += [
            {"action": "shell", "resource": cmd, "effect": "allow"}
            for cmd in meta["comandos_permitidos"]
        ]
    if "web" in meta["herramientas"]:
        permisos.append({"action": "webfetch", "resource": "*", "effect": "allow"})
    fm = {
        "description": meta["descripcion"],
        "mode": "all",  # el orquestador lo corre como agente principal
        "steps": meta["pasos_max"],
        "permissions": permisos,
    }
    modelo = modelos[meta["nivel_modelo"]]["opencode"]
    if modelo:
        fm["model"] = modelo
    return _componer(fm, meta["id"], cuerpo)


def _componer(fm: dict, rol_id: str, cuerpo: str) -> str:
    cabecera = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000)
    return f"---\n{cabecera}---\n\n{AVISO.format(id=rol_id)}\n{cuerpo}"


def generar() -> dict[Path, str]:
    modelos = yaml.safe_load((FUENTE / "models.yaml").read_text(encoding="utf-8"))[
        "niveles"
    ]
    archivos: dict[Path, str] = {}
    for ruta in sorted(FUENTE.glob("*.md")):
        if ruta.name.startswith("_") or ruta.name == "README.md":
            continue
        meta, cuerpo = leer_rol(ruta)
        if meta["nivel_modelo"] not in modelos:
            raise ValueError(
                f"{ruta.name}: nivel_modelo '{meta['nivel_modelo']}' no existe en models.yaml"
            )
        archivos[SALIDAS["claude"] / ruta.name] = a_claude(meta, cuerpo, modelos)
        archivos[SALIDAS["opencode"] / ruta.name] = a_opencode(meta, cuerpo, modelos)
    return archivos


def main() -> int:
    check = "--check" in sys.argv[1:]
    try:
        esperados = generar()
    except ValueError as error:
        print(f"Rol inválido: {error}")
        return 1
    if "--validar" in sys.argv[1:]:
        print(f"Roles válidos ({len(esperados) // 2}).")
        return 0
    existentes = {p for d in SALIDAS.values() if d.exists() for p in d.glob("*.md")}
    desactualizados = [
        p
        for p, txt in esperados.items()
        if not p.exists() or p.read_text(encoding="utf-8") != txt
    ]
    sobrantes = sorted(existentes - esperados.keys())

    if check:
        for p in desactualizados + sobrantes:
            print(f"Desactualizado: {p.relative_to(RAIZ)}")
        if desactualizados or sobrantes:
            print("Corre: uv run scripts/gen_agents.py")
            return 1
        print(f"Agentes al día ({len(esperados) // 2} roles).")
        return 0

    for p, txt in esperados.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt, encoding="utf-8", newline="\n")
    for p in sobrantes:
        p.unlink()
    print(f"Generados {len(esperados) // 2} roles para Claude Code y OpenCode.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
