# AGENTS.md — Fábrica de Software AI

Este archivo es la **fuente única de verdad operativa** para todos los agentes (Claude Code lo lee vía `CLAUDE.md`, Gemini vía `GEMINI.md`, OpenCode lo lee directo).
Antes de cualquier tarea lee también:
- `docs/constitution.md`: principios innegociables.
- `docs/frameworks.md`: qué framework aplica en cada etapa, con qué evidencia y en qué ola se adopta. No exijas un framework de una ola que aún no está activa.

## 1. Stack del proyecto (completar al instanciar)
- **Frontend:** `[Ej. React + Vite + TypeScript]`
- **Backend:** Python 3.13 + FastAPI, monolito modular con arquitectura hexagonal (ADR 0001 y 0003). Dependencias con uv; solo las de `.agents/dependencias.yaml`
- **Datos / caché:** `[Ej. PostgreSQL 16 + Redis 7]`
- **Infraestructura:** OpenTofu + contenedores en Azure Container Apps
- **CI/CD:** GitHub Actions (acciones fijadas por SHA)

## 2. Ciclo de vida: 8 etapas y 6 gates
Kanban con stage-gates. El responsable (el dueño del repo) es el único humano y aprueba G1, G2, G3, G5 y G6. G4 es automático (CI).

~~~text
0. INTAKE ............ Analista de negocio ── issue claro + apetito (S/M/L)
        │ G1  Idea aprobada (responsable)
        ▼
1. DOMINIO ........... Modelador de dominio ─ DDD + Event Storming → docs/domain/
2. ESPECIFICACIÓN .... Especificador ──────── spec EARS + Gherkin → docs/specs/, features/
        │ G2  Dominio + spec aprobados en el mismo PR (responsable)
        ▼
3. ARQUITECTURA ...... Arquitecto ─────────── C4 + ADR + contratos → docs/architecture/, docs/adr/, api/
                       Analista de seguridad ─ STRIDE + nivel ASVS → docs/security/
                       Desarrollador frontend ─ diseño UX → docs/ux/, design/tokens/
        │ G3  Diseño aprobado (responsable)
        ▼
4. CONSTRUCCIÓN ...... Desarrollador ──────── TDD, una tarea a la vez → frontend/, backend/
                       QA ─────────────────── Gherkin automatizado → tests/
        │ G4  CI en verde (automático): secretos, lint, tests, SAST, dependencias, IaC
        ▼
5. VERIFICACIÓN ...... Revisor de código (familia de modelo distinta al autor)
                       Analista de seguridad (riesgo MEDIO y ALTO)
        │ G5  Merge a main (responsable)
        ▼
6. RELEASE ........... Ingeniero de plataforma ─ deploy a test, SBOM, plan de rollback
        │ G6  Paso a producción (responsable)
        ▼
7. OPERACIÓN ......... SRE de soporte ─ triage, reproducción con test que falla, RCA → docs/postmortems/

Transversal: Guardián de contexto ─ mantiene AGENTS.md, docs/context/ y el simulacro mensual.
~~~

Reglas del flujo:
- Ningún agente salta etapas ni aprueba gates. Si falta información, pregunta o escala; no inventa.
- Máximo 3 reintentos por etapa; luego escala al responsable.
- Un issue tiene una sola ejecución de agente activa a la vez.

## 3. Enrutamiento por riesgo
El riesgo se decide **por historia, en G1**: un agente lo propone y el responsable lo confirma. Ante la duda, sube un nivel. Un agente puede proponer subirlo después, nunca bajarlo.

- **BAJO, camino corto (ADR 0004):** `/backlog` → `/story` → `/pair` en Claude Code. Un sí en `/story` reemplaza a G2 y G3. G4 (CI), la revisión y G5 no cambian.
- **MEDIO y ALTO, camino completo:** las 8 etapas y 6 gates de la sección 2.

| Riesgo | Ejemplos | Revisión obligatoria | ASVS |
|---|---|---|---|
| BAJO | Texto, documentación, estilos sin lógica; endpoints técnicos sin datos, sin autenticación y sin lógica de negocio (por ejemplo `/health`) | Revisor de código | L1 |
| MEDIO | Endpoints nuevos que leen o escriben datos, vistas con datos, validaciones, migraciones simples | Revisor + Analista de seguridad | L2 |
| ALTO | Esquemas SQL/RLS, autenticación/RBAC, lógica financiera, datos personales, integraciones externas | Revisor + Analista de seguridad + Arquitecto | L2 |

## 4. Mapa del repositorio y quién escribe dónde
La guardia de rutas de la CI rechaza ramas de agente que toquen rutas fuera de su rol.

| Ruta | Contenido | Escribe |
|---|---|---|
| `docs/domain/` | Glosario, context map, Event Storming, agregados | Modelador de dominio |
| `docs/specs/`, `features/` | Specs EARS y escenarios Gherkin | Especificador |
| `docs/architecture/`, `docs/adr/`, `api/` | C4, ADR, contratos OpenAPI | Arquitecto |
| `docs/security/` | Threat models, hallazgos, autoevaluación SAMM | Analista de seguridad |
| `docs/ux/`, `design/tokens/` | Diseños y tokens de diseño | Desarrollador (perfil frontend) |
| `frontend/`, `backend/` | Código y tests unitarios | Desarrollador |
| `tests/acceptance/`, `tests/e2e/`, `tests/regression/` | Pruebas de aceptación, end-to-end y de regresión | QA |
| `.github/`, `infra/`, `scripts/` | Pipelines, IaC (OpenTofu) y scripts de la fábrica | Ingeniero de plataforma |
| `docs/postmortems/`, `docs/runbooks/` | Post-mortems y runbooks | SRE de soporte |
| `docs/context/`, `AGENTS.md`, `README.md`, `CHANGELOG.md` | Paquete de contexto y documentación general | Guardián de contexto |
| `.claude/skills/` | Skills del camino corto (`/backlog`, `/story`, `/pair`) | Solo el responsable |
| `.agents/` | Fuente única de los roles de agente y `models.yaml` | Solo el responsable |
| `.claude/agents/`, `.opencode/agents/` | Roles generados por `scripts/gen_agents.py`; no se versionan | Nadie: se generan |

## 5. Reglas de Git (Trunk-Based Development)
- Nunca push directo a `main`. Todo entra por PR y solo el responsable integra.
- Ramas de vida corta (menos de 2 días): `agent/<rol>/<issue>`, `feat/US-XX`, `fix/US-XX`, `chore/<tema>`.
- Commits en formato Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `ci:`).

## 6. Comandos
- Validación local determinística: `./scripts/check.sh`
- Hooks locales: `pre-commit install` (una vez por clon)
- Generar los roles tras clonar o editar `.agents/`: `uv run scripts/gen_agents.py`
- Crear o actualizar etiquetas desde `.github/labels.yml`: `uv run scripts/sync_labels.py`

Etiquetas, plantillas de issue y tablero: `docs/guia-github.md`. Ningún agente pone etiquetas `gate:*` ni `prioridad:*`.

> Los 11 roles se definen en `.agents/` (ver `.agents/README.md`).
