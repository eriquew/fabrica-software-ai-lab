# Guía: operar la fábrica en GitHub

Cómo se ve el trabajo día a día con GitHub Issues, etiquetas y Projects. Pensada para quien nunca usó Projects.

## 1. Las piezas

| Pieza | Qué es | Dónde |
|---|---|---|
| **Issue** | Una unidad de trabajo: una idea, un bug o una tarea | Pestaña *Issues* del repo |
| **Plantilla** | Formulario que se llena al crear el issue | `.github/ISSUE_TEMPLATE/` |
| **Etiqueta** | Marca que dice tipo, etapa, gate, área, riesgo o prioridad | `.github/labels.yml` |
| **Project** | Tablero Kanban con una columna por etapa | Pestaña *Projects* de tu perfil |
| **Sub-issue** | Tarea hija de una idea; la crea el Arquitecto | Dentro del issue padre |

### Cómo se conectan

```mermaid
flowchart TB
  TU(["Tú<br/>decides y apruebas"])
  TAB["Tablero kanban<br/>por construir"]
  subgraph GH["Repositorio en GitHub"]
    ISS["Issues<br/>ideas e historias"]
    PR["Pull request (PR)<br/>cambio propuesto"]
    MAIN["Rama main<br/>versión oficial"]
    ORQ["Actions: orquestador<br/>hace trabajar a los agentes"]
    CI["Actions: CI<br/>pruebas y seguridad (G4)"]
  end
  OR["OpenRouter<br/>modelos de IA"]

  TU -->|"1. idea y aprobación"| ISS
  ISS -->|"2. tu orden"| ORQ
  ORQ <-->|"3. usa un modelo"| OR
  ORQ -->|"4. abre un PR"| PR
  PR <-->|"5. revisa: verde o rojo"| CI
  TU -->|"6. apruebas"| PR
  PR -->|"7. se integra"| MAIN
  GH -.->|"solo lee"| TAB
```

Los pasos 2 a 7 se repiten en cada etapa. El tablero solo muestra: la información vive en los issues y los PR.

## 2. El recorrido de una idea

Hay dos caminos y los separa el riesgo, que tú confirmas en G1.

### Camino corto: riesgo BAJO

En Claude Code, dentro de la carpeta del repo:

| Comando | Qué hace | Qué decides tú |
|---|---|---|
| `/backlog <idea>` | Divide la idea en historias y propone su riesgo | Qué historias crear y su riesgo (G1) |
| `/story N` | Escribe hasta 3 criterios y un plan corto | Si eso es lo que quieres (G2 y G3 juntos) |
| `/pair N` | Construye en pasos pequeños, con una prueba primero | Cada paso, y si se guarda y se abre el PR |

Después, la CI revisa el PR (G4), pides `/revisar` y lo integras (G5). Todavía no hay un control automático que detecte un riesgo mal puesto: míralo con cuidado en G1.

### Camino completo: riesgo MEDIO y ALTO

```mermaid
flowchart LR
  A["Creas un issue<br/>plantilla Idea"] --> B["stage:intake<br/>Analista completa"]
  B -->|"pones gate:g1-ok"| C["stage:dominio + stage:spec<br/>PR de dominio y spec"]
  C -->|"gate:g2-ok"| D["stage:arquitectura<br/>PR de diseño"]
  D -->|"gate:g3-ok"| E["stage:construccion<br/>sub-issues de tarea"]
  E -->|"CI verde = G4"| F["stage:verificacion<br/>revisiones"]
  F -->|"merge = G5"| G["stage:release<br/>deploy a test"]
  G -->|"gate:g6-ok"| H["stage:operacion"]
```

Tú solo haces tres cosas: **crear issues**, **poner etiquetas `gate:*`** y **integrar PRs**. Todo lo demás lo hacen los agentes. Hasta que exista el orquestador (paso 3c), las etiquetas `stage:*` y las columnas del tablero las mueves a mano.

## 3. Las etiquetas

| Grupo | Para qué | Quién las pone |
|---|---|---|
| `tipo:*` | Idea, historia, bug, tarea o incidente | La plantilla o `/backlog` |
| `stage:*` | En qué etapa está (una sola a la vez) | El orquestador (por ahora tú) |
| `gate:*` | Tu aprobación; dispara la siguiente etapa | **Solo el responsable** |
| `area:*` | Backend, frontend, plataforma o docs; elige el perfil del Desarrollador | Arquitecto |
| `riesgo:*` | Bajo, medio o alto; decide quién revisa | Analista de negocio (sugiere), tú confirmas |
| `apetito:*` | S (1 día), M (1 semana), L (2 semanas) | Analista sugiere, tú confirmas en G1 |
| `prioridad:*` | Orden de trabajo | **Solo el responsable** |
| `sev:*`, `rca:*` | Severidad de incidentes y causa raíz | SRE de soporte |
| `datos:confidencial` | Nunca se envía a un modelo | Analista o tú |

Para agregar o cambiar etiquetas: edita `.github/labels.yml` y corre `uv run scripts/sync_labels.py`. En un repo creado desde esta plantilla, corre `uv run scripts/sync_labels.py dueño/repo` una vez.

## 4. Crear el tablero (una sola vez)

GitHub Projects vive en tu perfil y puede mostrar issues de varios repos. Desde PowerShell:

```powershell
# 1. Dar a gh permiso para Projects (abre el navegador)
gh auth refresh -s project

# 2. Crear el proyecto; anota el número que devuelve (por ejemplo 1)
gh project create --owner "@me" --title "Fábrica de Software"

# 3. Crear el campo Etapa con las 8 columnas (cambia 1 por tu número)
gh project field-create 1 --owner "@me" --name "Etapa" --data-type SINGLE_SELECT --single-select-options "0 Intake,1 Dominio,2 Especificación,3 Arquitectura,4 Construcción,5 Verificación,6 Release,7 Operación"

# 4. Enlazar el repo al proyecto
gh project link 1 --owner "@me" --repo eriquew/fabrica-software-ai-lab
```

Luego, en el navegador (`gh project view 1 --owner "@me" --web`):

1. **Vista de tablero:** pestaña de la vista → *Layout: Board* → *Column by: Etapa*.
2. **Límites WIP:** en el menú `...` de cada columna, *Set limit*. Sugerido: 3 en Construcción y 2 en Verificación. GitHub solo avisa cuando se pasa, no bloquea.
3. **Agregar issues solos:** *Settings* del proyecto → *Workflows* → *Auto-add to project* → filtro `is:issue is:open` → activar. En el plan gratuito hay un solo flujo de auto-agregado, alcanza para este repo.
4. Oculta la columna *No Etapa* o úsala como bandeja de entrada.

## 5. Rutina diaria (5 minutos)

1. Abre el tablero y mira la columna **0 Intake**: lee lo que completó el Analista y responde sus preguntas.
2. Aprueba o rechaza: etiqueta `gate:g1-ok` o `gate:rechazado` con un comentario.
3. Revisa los PRs que esperan G2, G3 o G5 (`gh pr list`).
4. Si una columna pasa su límite WIP, no apruebes nada nuevo hasta que baje.

## 6. Límites honestos

- Projects no mueve tarjetas por etiqueta: etiqueta y columna se actualizan a mano.
- `main` se protege con `.github/ruleset-main.json`, pero GitHub Free solo lo permite en repos públicos. En uno privado quedan la guardia de rutas y la auditoría de `main` (sección 7), que avisan pero no impiden un push directo.
- El responsable puede editar o quitar esa protección: evita errores, no a quien controle su cuenta.
- Un PR de `agent/ingeniero-plataforma/*` puede editar `.github/workflows/`, incluido el workflow que corre la guardia. Revisa esos cambios línea por línea antes de integrar.

## 7. Qué revisa la CI (G4)

Cada PR hacia `main` corre estos controles, agrupados en dos jobs; G4 está en verde solo si todos pasan.

| Control | Qué revisa | Si falla |
|---|---|---|
| Gitleaks | Secretos en todo el historial del PR | Quita el secreto y rótalo: ya quedó expuesto |
| Gobernanza | Los 11 roles de `.agents/` son válidos, pruebas de los scripts y, en ramas `agent/<rol>/*`, que solo toquen las rutas de `escribe` de ese rol | El agente se salió de su rol: no integres; pide que rehaga el cambio |
| Auditoría de workflows | `actionlint` (errores en los YAML) y `zizmor` (inyección de comandos, permisos excesivos, acciones sin fijar) | Corrige el workflow antes de integrar |
| Semgrep CE | Código inseguro (SAST): inyección, deserialización insegura, criptografía débil y el OWASP Top 10, en Python, TypeScript, Dockerfile y más | Corrige el código; si es un falso positivo, márcalo con `# nosemgrep: <regla>` y explica por qué en el PR |
| Ruff | Estilo y errores comunes en Python | Corre `./scripts/check.sh` en tu PC |
| Trivy | Vulnerabilidades HIGH y CRITICAL en dependencias y errores de configuración en IaC | Actualiza la dependencia o documenta la excepción |

**Minutos de Actions.** En repos privados, GitHub Free incluye 12 USD al mes, unos 2.000 minutos entre todos tus repos, y cobra cada job como un minuto completo o más. Por eso la CI tiene solo dos jobs, `Seguridad` y `Calidad`, con un paso por herramienta. Mira tu consumo en [Billing](https://github.com/settings/billing). Si se agota, GitHub no inicia ningún job y los PR quedan en rojo hasta el próximo ciclo o hasta que agregues un presupuesto.

**Protección de `main`.** Exige un PR con los dos jobs en verde, solo permite *squash* e impide borrar la rama o reescribir su historial. No pide aprobaciones, porque nadie puede aprobar su propio PR y hay una sola persona. Para activarla una vez, desde la raíz del repo y cambiando `dueño/repo`:

```powershell
gh api -X POST repos/dueño/repo/rulesets --input .github/ruleset-main.json
```

Si renombras un job de la CI, cambia también su nombre en ese archivo y en la regla activa; si no, ningún PR se podrá integrar.

La guardia usa el script y los roles de `main`, no los del PR, para que una rama no pueda ampliar sus propios permisos.

Además, cada push a `main` corre la **Auditoría de main**: si el commit no viene de un PR integrado, o fue un force push, abre un issue `sev:1`. Qué hacer en ese caso: `docs/runbooks/auditoria-main.md`.

## 8. Identidad del orquestador (GitHub App)

El orquestador actúa con una GitHub App propia, instalada solo en este repo, con escritura en Contents, Issues y Pull requests y **sin acceso a Workflows**. Usa la variable `ORQ_CLIENT_ID` y el secreto `ORQ_PRIVATE_KEY`.

Para rotar la clave: en la App, **Credentials > Key pairs > New key**; guarda el nuevo `.pem` como `ORQ_PRIVATE_KEY`, corre `gh workflow run verificar-app.yml` y, si pasa, borra en GitHub la clave anterior y el `.pem` de tu PC.

## 9. Orquestador: intake automático (etapa 0)

Al crear un issue con la plantilla **Idea**, el Analista de negocio publica el intake como comentario en unos minutos. Tú decides G1.

```mermaid
sequenceDiagram
  actor W as Responsable
  participant I as Issue
  participant A as Job analizar (solo lectura)
  participant M as Modelo gratuito (OpenRouter)
  participant P as Job publicar
  W->>I: Crea la idea
  I->>A: Se activa el workflow
  A->>A: Descarga issue y lista de issues, genera los roles
  A->>A: Revisa la clasificación de los datos (si hay duda, te pregunta y se detiene)
  A->>M: OpenCode corre al Analista (máximo 15 pasos, 10 minutos)
  M-->>A: Intake
  A->>A: Valida secciones, limpia el texto
  A->>P: Solo el texto
  P->>I: Comentario con el intake
  W->>I: Decide G1
```

| Acción | Comando |
|---|---|
| Repetir un intake | `gh workflow run orquestador-intake.yml -f issue=14` |
| Probar otro modelo gratuito | agrega `-f modelo=openrouter/autor/modelo:free` |
| Confirmar que no hay datos privados | agrega `-f datos_ok=true` |
| Pausar el orquestador | `gh variable set ORQ_PAUSA --body true` |
| Reanudarlo | `gh variable delete ORQ_PAUSA` |

Controles: el job que corre el modelo no puede escribir en GitHub; el Analista no tiene shell, web ni acceso fuera del repo; solo se aceptan modelos `:free`; y del resultado se quitan imágenes, HTML y menciones. Límite: la clave de OpenRouter vence el 9 de junio de 2027.

**Datos:** se prioriza la calidad del modelo sobre la privacidad. El proveedor puede guardar y usar para entrenar el texto de la idea, sus comentarios, los títulos de los otros issues, `AGENTS.md` y los archivos que lea el Analista.

| Clasificación en la idea | Qué hace el orquestador |
|---|---|
| Ficticio, Público | Corre solo |
| Interno, No sé todavía, vacío | Te pregunta en el issue y espera tu confirmación |
| Confidencial | No la envía, ni con confirmación |

La cuenta de OpenRouter debe permitir modelos gratuitos que entrenan: [Settings > Privacy](https://openrouter.ai/settings/privacy).

## 10. Orquestador: dominio y spec (etapas 1 y 2)

El Modelador de dominio y el Especificador trabajan en la misma rama, `agent/modelador-dominio/<issue>`, porque G2 aprueba los dos documentos en un solo PR.

```mermaid
sequenceDiagram
  actor W as Responsable
  participant I as Issue
  participant O as Orquestador
  participant M as Modelo (OpenRouter)
  participant P as PR
  W->>I: Pone gate:g1-ok
  I->>O: Activa al Modelador
  O->>M: Pide el modelo de dominio
  M-->>O: Archivos en docs/domain/
  O->>P: Valida y abre el PR
  W->>P: /corregir dominio (si hace falta)
  W->>P: /especificar con tus decisiones
  P->>O: Activa al Especificador
  O->>M: Pide spec y escenarios
  M-->>O: Archivos en docs/specs/ y features/
  O->>P: Valida y agrega un commit
  W->>P: /corregir spec (si hace falta)
  W->>P: G2: revisa los dos e integra
```

| Qué quieres | Qué haces |
|---|---|
| Empezar la etapa 1 | pon `gate:g1-ok` en el issue |
| Pedir la spec | comenta en el PR `/especificar`, con tus decisiones a continuación si las hay |
| Corregir el dominio | comenta en el PR `/corregir dominio <qué cambiar>` |
| Corregir la spec | comenta en el PR `/corregir spec <qué cambiar>` |
| Repetir todo | borra la rama y corre `gh workflow run orquestador-documentos.yml -f issue=14` |
| Borrar la rama (cierra su PR) | `gh api -X DELETE repos/eriquew/fabrica-software-ai-lab/git/refs/heads/agent/modelador-dominio/14` |

**Qué se comprueba solo antes de publicar** (el modelo recibe el error y reintenta, máximo 3 veces):

- Dominio: glosario y Event Storming presentes, y diagramas con sintaxis PlantUML válida.
- Spec: sección "Fuera de alcance", Gherkin válido en español, cada `RF-XX` con al menos un escenario, cada escenario con Dado, Cuando y Entonces, y al menos uno de error (`@error`).

**Controles:** solo cuentan tu etiqueta y tus comentarios; el modelo no tiene shell, web ni token de GitHub; cada rol entrega solo archivos de sus carpetas; nunca se pisa ni se fuerza una rama; y máximo 3 correcciones por documento. `ORQ_PAUSA` detiene todo.

**Límite:** se comprueba la forma, no el fondo. Si un requisito es correcto o un diagrama es claro lo decides tú en G2.

## 11. Orquestador: arquitectura (etapa 3)

Cuando integras el PR de dominio y spec y pones `gate:g2-ok`, el Arquitecto abre otro PR desde `agent/arquitecto/<issue>`. El orden importa: primero integra, luego pon la etiqueta.

```mermaid
sequenceDiagram
  actor W as Responsable
  participant I as Issue
  participant O as Orquestador
  participant M as Modelo (OpenRouter)
  participant P as PR de diseño
  W->>I: Pone gate:g2-ok
  I->>O: Activa al Arquitecto
  O->>O: Revisa que la spec ya esté en main
  O->>M: Pide el diseño
  M-->>O: Plan, diagramas C4, ADR y contrato
  O->>P: Valida y abre el PR
  W->>P: /corregir (si hace falta)
  W->>P: G3: revisa e integra
```

| Qué quieres | Qué haces |
|---|---|
| Empezar la etapa 3 | pon `gate:g2-ok` en el issue |
| Empezarla con decisiones tuyas, o repetirla | `gh workflow run orquestador-documentos.yml -f issue=14 -f rol=arquitecto -f decisiones="..."` |
| Corregir el diseño | comenta en su PR `/corregir <qué cambiar>` |

Para repetir la etapa, borra antes la rama `agent/arquitecto/<issue>`.

| Archivo | Qué trae |
|---|---|
| `docs/architecture/PLAN-NNN-<nombre>.md` | dónde se resuelve cada requisito y las tareas de construcción |
| `docs/architecture/c1`, `c2` y `c3` | diagramas C4 del sistema |
| `docs/adr/NNNN-<titulo>.md` | una decisión con sus opciones; integrar el PR la acepta |
| `api/<contexto>.yaml` | contrato OpenAPI 3.1, si hay API |

**Qué se comprueba solo:** cada RF y RNF aparece en el plan, cada RF tiene una tarea, los diagramas C4 se dibujan, cada ADR nuevo tiene al menos 2 opciones más el status quo, ningún ADR aceptado cambia y el contrato es OpenAPI 3.1 válido.

**Límites:** el Arquitecto corre sin web, así que las versiones y precios quedan "por confirmar". El threat model (riesgo MEDIO y ALTO) y el diseño UX todavía no están automatizados.

## 12. Orquestador: construcción (etapa 4)

Con el diseño integrado y `gate:g3-ok` puesto, tú decides cuándo empieza cada tarea del plan. El Desarrollador hace una tarea por PR. Si el plan marca la tarea con `(QA`, la hace QA, con el mismo comando y el mismo tope.

```mermaid
sequenceDiagram
  actor W as Responsable
  participant I as Issue
  participant O as Orquestador
  participant M as Modelo (OpenRouter)
  participant C as Contenedor sin red
  participant P as PR de código
  W->>I: /construir T1
  O->>I: Pregunta el modelo, con precios
  W->>I: /construir T1 con sonnet
  I->>O: Revisa G3 y lee la tarea del plan
  O->>M: Pide pruebas y código
  M-->>O: Archivos en backend/
  O->>C: Corre las pruebas
  C-->>O: Resultado
  O->>M: Devuelve los errores (máximo 3 intentos)
  O->>P: Abre el PR con costo y tiempo medidos
  W->>P: /corregir codigo (si hace falta)
  W->>P: G5: revisa e integra
```

| Qué quieres | Qué haces |
|---|---|
| Ver los modelos y precios, sin gastar | comenta en el issue `/construir T1` |
| Construir una tarea | comenta en el issue `/construir T1 con sonnet` (o `muse`, o `gratis`) |
| Construirla con decisiones tuyas | comenta `/construir T1 con sonnet <decisiones>` |
| Corregir el código | comenta en su PR `/corregir codigo <qué cambiar>` (máximo 3 veces) |
| Comparar modelos | `gh workflow run orquestador-codigo.yml -f issue=14 -f tarea=T1 -f modelo=openrouter/<autor>/<modelo>` |

No hay modelo por defecto: eliges en cada tarea, entre las `opciones` de `.agents/models.yaml`. Una corrección sigue con el modelo que abrió el PR. Cada modelo usa su propia rama y abre su propio PR. Integra el mejor y cierra los otros. Para repetir una tarea, borra antes su rama.

**Gasto.** `.agents/models.yaml` tiene la lista de modelos de pago permitidos y `tope_usd`, el máximo por corrida sumando sus 3 intentos. Solo tú lo editas. Hay tres frenos:

1. OpenRouter no acepta un proveedor más caro que el precio de la lista.
2. El orquestador suma el costo de cada paso y detiene el modelo al llegar al tope. El paso que cruza el tope sí se cobra, así que puede pasarse un poco.
3. El límite de la clave en OpenRouter corta todo lo demás.

**Qué se comprueba solo:** archivos solo en `backend/`, dependencias solo de `.agents/dependencias.yaml` y publicadas hace más de 7 días, al menos una prueba, pruebas en verde, Ruff, menos de 400 líneas y nada que silencie una revisión.

**QA (pruebas de aceptación).** Escribe solo en `tests/acceptance/` y convierte en pruebas cada escenario `.feature` de la spec, contra el servicio en ejecución. Pídela cuando las tareas del Desarrollador ya estén integradas. Se comprueba solo que:

- pasan todos los escenarios, 3 veces seguidas;
- fallan si el servicio no tiene ninguna ruta, salvo los `@error`. Así se detecta una prueba que no prueba nada;
- no importan código del backend.

La CI corre después estos escenarios en cada PR.

**Límites:** que las pruebas pasen no significa que prueben lo correcto. Para eso está el Revisor (sección 13). El perfil frontend tampoco está automatizado.

## 13. Orquestador: revisión (etapa 5)

Antes de G5, un modelo de otra familia busca lo que el autor no vio. Funciona en cualquier PR de este repo, también en los que escribe Claude fuera del orquestador.

```mermaid
sequenceDiagram
  actor W as Responsable
  participant P as PR
  participant O as Orquestador
  participant M as Modelo de otra familia
  W->>P: /revisar
  O->>P: Pregunta el modelo, con precios
  W->>P: /revisar con kimi
  P->>O: Comprueba la CI y quién escribió el código
  O->>M: Entrega el diff, la spec y una copia del PR
  M-->>O: Veredicto y hallazgos
  O->>O: Comprueba que cada archivo y línea existan
  O->>P: Comenta la revisión, con su costo
  W->>P: G5: decide e integra
```

| Qué quieres | Qué haces |
|---|---|
| Ver los modelos y precios, sin gastar | comenta en el PR `/revisar` |
| Revisar | comenta en el PR `/revisar con kimi` (o `mistral`, o `gemma`) |
| Revisar un PR sin firma de ningún modelo | agrega `autor humano` al final: `/revisar con kimi autor humano` |
| Pedir los cambios que aceptes | comenta `/corregir codigo <hallazgos>` y, con la CI en verde, `/revisar` otra vez |
| Comparar revisores | un comentario por modelo sobre el mismo commit; cuentan como una sola ronda |

En una rama `feat/US-N` (camino corto), el revisor recibe también los criterios y el plan del issue N, y los usa como spec.

**Veredictos:** `SIN BLOQUEOS`, `REQUEST_CHANGES` (hay al menos un bloqueante) y `NEEDS_HUMAN` (debes decidir tú). Máximo 3 rondas por PR.

**Qué se comprueba solo:** todos los jobs de la CI están en verde, el PR no tiene la etiqueta `datos:confidencial`, el revisor no es de la familia que firmó los commits, el veredicto coincide con los hallazgos y cada hallazgo apunta a un archivo y una línea que existen.

**Datos:** el modelo recibe una copia del repo y su proveedor puede guardarla. Al elegir un modelo confirmas que el PR no trae datos privados.

**Límites:** el revisor solo lee, no ejecuta. No ve los cambios de los lockfiles: los cubren Trivy, la espera de 7 días y la lista de dependencias aprobadas. Los mejores modelos encuentran cerca de la mitad de los errores y parte de sus avisos son falsos, así que `SIN BLOQUEOS` no garantiza nada. No bloquea el merge: la decisión de G5 sigue siendo tuya. La revisión de seguridad para riesgo MEDIO y ALTO todavía no está automatizada.
