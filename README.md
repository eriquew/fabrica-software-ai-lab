# Fábrica de Software AI (laboratorio)

Laboratorio público de una fábrica de software que opera **una persona con agentes de IA**. Cada idea pasa por etapas, y ningún agente aprueba ni integra su propio trabajo.

> **Es un experimento.** Usa solo datos ficticios. No abras issues con datos personales, claves ni información de una empresa. El repo no tiene licencia: puedes leer el código, pero no reutilizarlo.

## Cómo funciona

```mermaid
flowchart LR
  I[Idea] -->|G1| D[Dominio y spec]
  D -->|G2| A[Arquitectura]
  A -->|G3| C[Código y pruebas]
  C -->|G4: CI| R[Revisión]
  R -->|G5| M[main]
```

G1, G2, G3 y G5 los aprueba una persona. G4 es automático.

## Por dónde empezar

| Quiero | Leo |
|---|---|
| Entender las reglas y los roles | `AGENTS.md` |
| Usar los comandos y el tablero | `docs/guia-github.md` |
| Ver los principios | `docs/constitution.md` |
| Ver un ejemplo completo | `docs/specs/SPEC-014-ruta-de-vida.md` |

El ejemplo viene de otro repositorio, por eso cita un issue #14 que aquí no existe.

## Preparar tu copia local

1. `pre-commit install`
2. `uv run scripts/gen_agents.py`
3. `./scripts/check.sh`
