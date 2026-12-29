# 0001. Pila de backend y ruta de vida

- **Estado:** Propuesto
- **Fecha:** 2026-12-26
- **Decisores:** el responsable (aprueba), Arquitecto (propone)

## Contexto y problema

El issue #14 (aprobado en G1 y G2) exige exponer una ruta de vida fija (`/health`) para que el monitoreo sepa si el proceso está vivo. Hoy el repositorio no tiene `backend/` ni stack instalado: la sección 1 de `AGENTS.md` solo tiene ejemplos entre corchetes. Hay que elegir el lenguaje, el framework, el estilo de despliegue y la ruta concreta, dentro del apetito S (1 día) y del alcance de vida solo (sin dependencias, sin reinicio automático).

## Opciones consideradas

1. Python + FastAPI, monolito modular con arquitectura hexagonal, ruta `GET /health` (propuesta del responsable para esta etapa).
2. FastAPI como servicio independiente (microservicio) con su propio contenedor y ruta de vida.
3. Status quo: no crear backend; dejar la ruta de vida para cuando exista un servicio desplegado.

## Decisión

Elegimos la **opción 1** porque el responsable la indicó para esta etapa, cumple el apetito S de #14, reutiliza el stack de referencia de `AGENTS.md` (pendiente de instanciar) y el monolito modular minimiza la operativa de una fábrica de una persona. La ruta es `GET /health` sin autenticación, sin consultar dependencias y sin efectos secundarios, según RD-1, RD-2 y RD-3. El servicio que expone `/health` es el backend del monolito modular; su proyecto se crea en la tarea T1 del plan.

## Consecuencias

- Positivas: desarrollo rápido en una sola etapa de construcción; la arquitectura hexagonal evita acoplar la comprobación de vida a infraestructura; la ruta `/health` resuelve la duda abierta de nombre en la spec.
- Negativas y riesgos: la detección de caída en menos de 1 minuto depende del observador (fuera de alcance, se mueve al issue de plataforma).
- Qué haría revisar esta decisión: cambiar de lenguaje o framework, agregar dependencias a la comprobación de vida, o cambiar la ruta de `/health`.
