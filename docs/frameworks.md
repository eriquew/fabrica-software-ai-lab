# Marco de frameworks de la Fábrica

Este documento dice **qué framework usamos, en qué etapa y con qué evidencia** se comprueba. Un framework solo entra si produce algo verificable (un archivo, un check de CI o una decisión de gate). Si no, es ruido para una fábrica de una persona.

Estado: `Activo` (ya aplica), `Ajuste 3`, `3b`, `3c`, `Paso 4` (paso del plan en que se implementa) o `No por ahora`.

## Adopción gradual

La lista es una **guía viva, no una obligación desde el día uno**. Cada framework se adopta cuando la fábrica tiene el componente o el problema que resuelve.

| Ola | Cuándo | Frameworks |
|---|---|---|
| 1. Núcleo | Desde el primer proyecto | Kanban, DDD con glosario, Spec-Driven + Gherkin, TDD, ADR, Trunk-Based, CI/CD, escaneo de secretos y SAST |
| 2. Cuando aplique | Al aparecer el disparador | Event Storming (dominio con más de un flujo), STRIDE + ASVS L2 (riesgo MEDIO o ALTO), Contract Testing (API pública o varios servicios), reglas de arquitectura hexagonal (3b), evals y MCP (3c), OpenTelemetry y GitOps (paso 4) |
| 3. Madurez | Con proyectos pagos en marcha | Métricas DORA, OWASP SAMM y NIST AI RMF (revisión anual) |

Cómo cambia la lista:
- Se revisa cada trimestre, o antes si sale un framework mejor.
- Un framework entra, sale o se reemplaza con un ADR aprobado por el responsable, que diga qué evidencia produce y qué deja de hacerse.

## Mapa por etapa

```mermaid
flowchart LR
  E0["0 Intake<br/>Kanban + apetito Shape Up"] -->|G1| E1["1 Dominio<br/>DDD + Event Storming"]
  E1 --> E2["2 Especificación<br/>Spec-Driven + BDD"]
  E2 -->|G2| E3["3 Arquitectura<br/>Hexagonal + C4 + ADR<br/>STRIDE + ASVS"]
  E3 -->|G3| E4["4 Construcción<br/>TDD + SOLID/GRASP/GoF<br/>12-Factor + OpenTelemetry"]
  E4 -->|G4 CI| E5["5 Verificación<br/>Contract Testing + revisión"]
  E5 -->|G5| E6["6 Release<br/>CI/CD + GitOps + SBOM"]
  E6 -->|G6| E7["7 Operación<br/>DORA + RCA"]
  AI["Capa de agentes IA<br/>Eval-Driven + MCP + NIST AI RMF"] -.-> E1 & E2 & E3 & E4 & E5
```

## Tabla de frameworks

| Capa | Framework | Dónde aplica | Evidencia verificable | Estado |
|---|---|---|---|---|
| 1. Flujo | Kanban | Tablero GitHub Projects, límite de WIP por columna | Columnas = etapas 0 a 7, WIP visible | Ajuste 4 |
| 1. Flujo | Shape Up (solo el **apetito**) | Etapa 0, gate G1 | Campo `apetito` (S: 1 día, M: 1 semana, L: 2 semanas) en el issue; si se excede, vuelve a G1 en vez de crecer | Ajuste 4 |
| 1. Flujo | Scrum | No | Con un solo humano, sprints y ceremonias suman costo sin control extra; Kanban + apetito cubre la cadencia | No por ahora |
| 2. Dominio | DDD estratégico y táctico | Etapa 1 | `docs/domain/<contexto>/`: glosario, context map, agregados, eventos | Activo |
| 2. Dominio | Event Storming (versión escrita) | Etapa 1 | `docs/domain/<contexto>/event-storming.md` con eventos, comandos, políticas y agregados | Activo |
| 3. Arquitectura | Clean / Hexagonal | Etapas 3 y 4 | Dominio sin imports de infraestructura; regla verificada con `import-linter` (Python) o `dependency-cruiser` (TS) | 3b |
| 3. Arquitectura | C4 (contexto, contenedores, componentes) | Etapa 3 | `docs/architecture/` en PlantUML C4 | Activo |
| 3. Arquitectura | ADR (formato MADR) | Etapa 3 y cualquier decisión técnica | `docs/adr/NNNN-titulo.md` | Activo |
| 4. Especificación | Spec-Driven Development | Etapa 2 | `docs/specs/NNN-nombre/spec.md` (EARS) aprobado en G2 | Activo |
| 4. Especificación | BDD (Gherkin) | Etapas 2 y 5 | `features/*.feature`, cada escenario ligado a un `RF-XX` y automatizado | Activo |
| 4. Pruebas | TDD | Etapa 4 | Test en rojo antes del código; cobertura de ramas mínima en CI | Activo (umbral en 3b) |
| 4. Pruebas | Contract Testing | Etapa 5, solo si hay API pública o más de un servicio | Contratos OpenAPI en `api/` verificados con Schemathesis; Pact si hay consumidores externos | 3b |
| 5. Cloud-native | The Twelve-Factor App | Etapa 4 | Config solo por variables de entorno, procesos sin estado, logs a stdout; revisado en el checklist del revisor | Activo |
| 5. Cloud-native | OpenTelemetry | Etapas 4 y 7 | Trazas, métricas y logs con OTel SDK; exportador a Azure Monitor | Paso 4 |
| 6. Entrega | Trunk-Based Development | Etapas 4 a 6 | Ramas de vida corta (`agent/*`, `feat/*`) de menos de 2 días, integradas por PR a `main` | Activo |
| 6. Entrega | CI/CD | Etapas 4 a 6 | Workflows en `.github/workflows/` con acciones fijadas por SHA | Activo |
| 6. Entrega | GitOps (principios) | Etapa 6 y Paso 4 | Todo el estado deseado en Git; `tofu apply` solo desde el workflow tras G6. Sin Argo CD/Flux: requieren Kubernetes y usamos Azure Container Apps | Paso 4 |
| 6. Entrega | Métricas DORA | Etapa 7, revisión mensual | Frecuencia de despliegue, lead time, tasa de fallo, tiempo de recuperación y tasa de retrabajo, calculadas desde GitHub | 3d |
| 7. Seguridad | Threat Modeling STRIDE | Etapa 3, riesgo MEDIO y ALTO | `docs/security/threat-models/` (OWASP Threat Dragon) aprobado en G3 | Activo |
| 7. Seguridad | OWASP ASVS 5.0 | Etapas 2 y 3 | Nivel por riesgo (BAJO: L1, MEDIO y ALTO: L2) como requisitos no funcionales en la spec | Activo |
| 7. Seguridad | OWASP SAMM | Fábrica completa | Autoevaluación anual en `docs/security/samm/`; no por proyecto | Activo (anual) |
| 8. Agentes IA | Eval-Driven Development | Cambios de prompt o modelo | `evals/<rol>/` con tareas de referencia; un cambio de prompt o modelo no se integra si baja la puntuación | 3c |
| 8. Agentes IA | MCP (Model Context Protocol) | Herramientas de los agentes | Lista permitida de servidores MCP fijados por versión, solo lectura por defecto, sin secretos de producción | 3c |
| 8. Agentes IA | NIST AI RMF (Govern, Map, Measure, Manage) | Gobierno de la fábrica | Tabla de correspondencia con los controles que ya existen; no es certificación | 3c |
| 8. Agentes IA | OWASP Top 10 for Agentic Applications | Sandbox y orquestador | Controles del sandbox y permisos por rol | Activo |
| Código | SOLID, GRASP, patrones GoF, Clean Code | Etapas 4 y 5 | Checklist del revisor de código y reglas de linter (complejidad, tamaño de funciones) | Ajuste 3 |

## Solapamientos y decisiones honestas

- **Kanban y Scrum compiten**: elegimos Kanban con apetito de Shape Up. Si un cliente exige sprints, se adopta la cadencia de Scrum sin cambiar las etapas.
- **Spec-Driven, BDD y TDD no se duplican**: la spec (EARS) dice *qué*, el Gherkin lo vuelve verificable y TDD lo implementa. Un `RF-XX` debe aparecer en los tres.
- **GitOps completo exige Kubernetes**. Con Container Apps aplicamos sus principios (Git como fuente de verdad, cambios por PR, despliegue desde el pipeline) sin agregar Argo CD o Flux.
- **SAMM y NIST AI RMF son marcos de madurez**, no controles de pipeline: se revisan una vez al año para no gastar esfuerzo en papeleo.
- **Contract Testing** solo cuando exista un contrato que pueda romperse (API pública o varios servicios). En un monolito modular las interfaces públicas de los módulos ya se prueban con tests normales.
- **MCP abre superficie de ataque** (envenenamiento de herramientas, exfiltración). Por eso entra con lista permitida y versión fijada, igual que las GitHub Actions.
