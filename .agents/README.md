# Roles de agente: fuente única

Cada rol se define **una sola vez** aquí, en español y sin depender de un motor. Un script genera la versión que entiende cada motor.

```mermaid
flowchart LR
  F[".agents/&lt;rol&gt;.md<br/>frontmatter neutral + prompt"] --> G["scripts/gen_agents.py"]
  M[".agents/models.yaml<br/>nivel → modelo"] --> G
  G --> C[".claude/agents/&lt;rol&gt;.md<br/>Claude Code"]
  G --> O[".opencode/agents/&lt;rol&gt;.md<br/>OpenCode"]
  G -. "en CI" .-> CI["Falla si un rol<br/>está mal definido"]
```

Por qué así:
- Claude Code y OpenCode usan formatos distintos (herramientas vs. lista de permisos). Mantener dos copias a mano termina en roles que dicen cosas diferentes.
- Sin symlinks, para que funcione igual en Windows.
- Cambiar de modelo es editar `models.yaml`; los roles declaran un nivel (`alto`, `medio`, `economico`), no un modelo.

## Cómo editar un rol
1. Edita `.agents/<rol>.md` (copia `_plantilla.md` para uno nuevo).
2. Corre `uv run scripts/gen_agents.py` (también después de clonar el repo).
3. Haz commit solo de `.agents/`.

Los archivos en `.claude/agents/` y `.opencode/agents/` se generan, **no se editan a mano y no se versionan** (están en `.gitignore`). El orquestador los genera antes de cada ejecución.

## Los 11 roles y de dónde vienen

| # | Rol (archivo) | Etapas | Nivel | Viene de (versión anterior) | Estado |
|---|---|---|---|---|---|
| 1 | Analista de negocio (`analista-negocio`) | 0 | económico | `ba-taiga` (parte de intake) | **Listo** |
| 2 | Modelador de dominio (`modelador-dominio`) | 1 | alto | Nuevo | **Listo** |
| 3 | Especificador (`especificador`) | 2 | medio | `ba-taiga` (EARS y Gherkin) | **Listo** |
| 4 | Arquitecto (`arquitecto`) | 3, 5 | alto | `architect` | **Listo** |
| 5 | Analista de seguridad (`analista-seguridad`) | 3, 5 | alto | `qa-secops` (parte de seguridad) | **Listo** |
| 6 | Desarrollador (`desarrollador`), perfiles frontend y backend | 3, 4 | medio | `developer` + `ui-ux` | **Listo** |
| 7 | QA (`qa`) | 4, 5, soporte | medio | `qa-secops` (parte de pruebas) | **Listo** |
| 8 | Revisor de código (`revisor-codigo`) | 5 | alto, otra familia | `review-code` | **Listo** |
| 9 | Ingeniero de plataforma (`ingeniero-plataforma`) | 6 | medio | `devops-platform` + release de `docs-release` | **Listo** |
| 10 | SRE de soporte (`sre-soporte`) | 7 | medio | Nuevo | **Listo** |
| 11 | Guardián de contexto (`guardian-contexto`) | todas | económico | Documentación de `docs-release` | **Listo** |

Los 8 roles anteriores se usaron como base y se eliminaron.

## Límites conocidos
- En Claude Code, las rutas de `escribe` no se pueden restringir desde el frontmatter: las hace cumplir la guardia de rutas de la CI (`scripts/guardia_rutas.py`).
- En OpenCode, los permisos por ruta se generan pero su comportamiento exacto se valida en el piloto (paso 3d).
