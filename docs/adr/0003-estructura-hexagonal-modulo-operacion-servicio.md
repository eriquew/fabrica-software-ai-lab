# 0003. Estructura hexagonal del módulo operacion_servicio

- **Estado:** Propuesto
- **Fecha:** 2026-12-26
- **Decisores:** el responsable (aprueba), Arquitecto (propone)

## Contexto y problema

El issue #14 (aprobado en G2) obliga a exponer `GET /health` como ruta de vida dentro del stack aprobado para esta etapa: Python + FastAPI, monolito modular. El contexto `operacion-servicio` es un bounded context genérico técnico, sin agregados ni persistencia, y la comprobación de vida no debe consultar bases de datos, caché ni servicios externos (RD-2) ni tener efectos secundarios (RD-3). Hay que decidir cómo se organiza internamente el módulo para que el dominio quede aislado del framework y sea verificable sin levantar la API.

## Opciones consideradas

1. Módulo `backend/modulos/operacion_servicio/` con arquitectura hexagonal: puerto de dominio `comprobarVida()` (interfaz sin imports de infraestructura), caso de uso que responde que el proceso vive mientras ejecuta, y adaptador de entrada FastAPI `GET /health` que invoca al puerto. (propuesta)
2. Lógica de vida escrita directamente en la ruta FastAPI, sin capa de dominio ni puerto.
3. Status quo: no crear el módulo ni su estructura hasta que exista un servicio que exponga el endpoint.

## Decisión

Elegimos la **opción 1** porque cumple el principio 4 de `docs/constitution.md` (arquitectura hexagonal: el dominio no depende de frameworks), permite probar `comprobarVida()` con pruebas unitarias rápidas sin TestClient ni servidor (ajustado al apetito S de un día), y hace evidente que la comprobación no toca dependencias (RD-2) ni muta estado (RD-3).

## Consecuencias

- Positivas: dominio aislado de FastAPI, regla de arquitectura verificable con `import-linter`, cero acoplamiento cruzado (otros módulos solo ven la ruta HTTP pública), fáciles de automatizar los escenarios Gherkin.
- Negativas y riesgos: algo más de código para un endpoint trivial; el servicio que expone el módulo se crea en la tarea T1 del plan.
- Qué haría revisar esta decisión: que se añada verificación de dependencias (readiness) al endpoint, o que el monolito se divida en varios servicios.
