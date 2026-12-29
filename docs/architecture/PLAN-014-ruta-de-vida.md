# PLAN-014 — Ruta de vida del servicio

- **Spec de referencia:** `docs/specs/SPEC-014-ruta-de-vida.md`
- **Módulos impactados:** `backend/` (proyecto, app FastAPI y módulo `backend/modulos/operacion_servicio/` del monolito modular)

## 1. Modelo de Datos y Seguridad

No hay tablas ni migraciones: el contexto no tiene agregados ni persistencia (ver `docs/domain/operacion-servicio/agregados.md`). Los datos son públicos; la respuesta no lleva versión, nombres de dependencias ni estado interno (RD-1, RF-05). Riesgo BAJO, ASVS L1: endpoint intencionalmente público sin autenticación, controles de escaneo de secretos y SAST en CI. No se envían datos personales a LLM externos.

## 2. Contratos de API y Eventos

Contrato: `api/operacion-servicio.yaml` (OpenAPI 3.1). Operación `GET /health` con `operationId: consultarVida`, respuesta `200 { "estado": "vivo" }`, sin autenticación. No hay eventos de dominio ni colas: el contexto no emite eventos (`VidaConfirmada` y `SondaFallida` son observaciones del observador, fuera de alcance de #14).

## 3. Fronteras Modulares y Decisiones Técnicas

Módulo `operacion_servicio` dentro del monolito modular backend, arquitectura hexagonal:
- Dominio: puerto de vida (interfaz `comprobarVida`) sin imports de infraestructura, base de datos ni red.
- Adaptador de entrada: ruta FastAPI `GET /health` sin autenticación.
- No hay adaptador de salida para vida (RD-2: no consulta BD, caché ni externos).
Cero acoplamiento cruzado: otros módulos no importan este módulo; se comunica solo por su ruta HTTP pública.

## 4. Estrategia de Pruebas

TDD en etapa 4: test en rojo antes del código. Pruebas unitarias del caso de uso y pruebas de integración contra el TestClient de FastAPI, ubicadas en `backend/tests/operacion_servicio/`. QA automatiza los escenarios Gherkin de `features/operacion-servicio/ruta-de-vida.feature` en `tests/acceptance/` (etapa 5). Cada escenario lleva la etiqueta del `RF-XX` que cubre.

## 5. Observabilidad

Logs a stdout (Twelve-Factor, principio 6 de `docs/constitution.md`). OpenTelemetry, trazas y métricas están fuera de alcance de #14 (paso 4 de `docs/frameworks.md`) y no se agregan aquí. No se registra cada sonda individualmente para no saturar logs; si se añade, será nivel info y sin datos internos.

## 6. Dónde se resuelve cada requisito

| Requisito | Dónde se resuelve | Cómo se comprueba |
|---|---|---|
| `RF-01` | Ruta `GET /health` sin autenticación en `backend/modulos/operacion_servicio/` | TestClient: `GET /health` devuelve 200 sin credenciales |
| `RF-02` | Adaptador de entrada FastAPI + puerto de vida | TestClient responde con éxito y el cuerpo indica que está vivo |
| `RF-03` | Dominio: `comprobarVida()` siempre responde vivo mientras el proceso ejecuta | 10 consultas seguidas, 10 respuestas con éxito |
| `RF-04` | Proceso caído → no hay servidor que responda (silencio); fuera de alcance medirlo desde el servicio | Escenario Gherkin con proceso detenido; el observador interpreta el silencio |
| `RF-05` | Respuesta `{ "estado": "vivo" }` únicamente | Test: el cuerpo tiene solo la clave `estado` |
| `RF-06` | Comprobación sin consultar BD, caché ni servicios externos | Test con base de datos no disponible: sigue respondiendo 200 |
| `RF-07` | Sin efectos secundarios ni mutaciones de estado | 1000 consultas, proceso sigue vivo y el estado no cambia |
| `RNF-01` | Ruta responde en menos de 200 ms en el 95 % de consultas | Prueba de carga ligera: 100 consultas, ≥ 95 por debajo de 200 ms |
| `RNF-02` | Riesgo BAJO, ASVS L1, opacidad RD-1 | Revisión de código + escaneo de secretos y SAST en CI |

## 7. Tareas

- [ ] **T1:** Crear el proyecto backend/ con uv: `pyproject.toml`, lockfile `uv.lock` y la aplicación FastAPI que monta el módulo `operacion_servicio` — *Cubre:* `RF-01`, `RF-02` — *Verificable:* `test -f backend/pyproject.toml && test -f backend/uv.lock && uv run --directory backend python -c "import fastapi"`
- [ ] **T2:** Puerto de vida en dominio y caso de uso `comprobarVida()` (sin BD, caché, externos ni efectos) — *Cubre:* `RF-01`, `RF-02`, `RF-03`, `RF-04`, `RF-06`, `RF-07` — *Verificable:* `pytest backend/tests/operacion_servicio/test_puerto_vida.py`
- [ ] **T3:** Adaptador de entrada FastAPI: ruta `GET /health`, sin autenticación, respuesta `{ "estado": "vivo" }` — *Cubre:* `RF-01`, `RF-02`, `RF-05` — *Verificable:* `pytest backend/tests/operacion_servicio/test_api.py` con TestClient
- [ ] **T4:** Prueba de rendimiento de la ruta de vida (100 consultas, ≥ 95 en menos de 200 ms) — *Cubre:* `RNF-01`, `RF-02` — *Verificable:* `pytest backend/tests/operacion_servicio/test_rendimiento.py`
- [ ] **T5:** Regla de arquitectura hexagonal: el dominio no importa infraestructura, base de datos ni red — *Cubre:* principio 4 de `docs/constitution.md` — *Verificable:* `pytest backend/tests/operacion_servicio/test_arquitectura_hexagonal.py`
- [ ] **T6:** (QA, etapa 5) Automatizar escenarios Gherkin de `features/operacion-servicio/ruta-de-vida.feature` — *Cubre:* `RF-01` a `RF-07` — *Verificable:* `pytest tests/acceptance/operacion_servicio/`

## 8. Supuestos y datos sensibles

- No hay datos sensibles: datos públicos y respuesta opaca (RD-1).
- Se asume un proceso sin estado (Twelve-Factor); el servicio que expone `GET /health` es el backend del monolito modular, creado en la tarea T1.
- El umbral de 200 ms (RNF-01) es un punto de partida, no una línea base medida.
- El intervalo de sonda, el umbral de fallos tolerados y el reinicio de contenedor pertenecen al observador (fuera de alcance, se mueven al issue de plataforma).
- Si se confirma que algún dato de la respuesta es interno, la clasificación de datos sube a interno y se revisa el nivel ASVS.
