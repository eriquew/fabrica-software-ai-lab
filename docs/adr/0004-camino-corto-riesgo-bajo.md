# 0004. Camino corto para historias de riesgo BAJO

- **Estado:** Propuesto
- **Fecha:** 2026-12-29
- **Decisores:** el responsable (aprueba)

## Contexto y problema
El piloto `/health`, de riesgo BAJO, tuvo 45 líneas de código, 302 de documentos y contratos, 310 de pruebas y 8 PR. El proceso completo no es proporcional para cambios así. La constitución (principios 1 y 2) exige dominio, spec y diseño aprobados antes de escribir código, y Gherkin por requisito.

## Opciones consideradas
1. Dos caminos según el riesgo: uno corto para BAJO y el completo para MEDIO y ALTO.
2. Simplificar el camino completo para todos.
3. Status quo.

## Decisión
Elegimos la **opción 1**, porque reduce pasos donde un error cuesta poco y conserva los controles donde cuesta mucho.

| | Camino corto (BAJO) | Camino completo (MEDIO y ALTO) |
|---|---|---|
| G1: idea y riesgo | sí, en `/backlog` | sí, con `gate:g1-ok` |
| G2 y G3: qué y cómo | un solo sí en `/story` | dos gates con sus PR |
| Pruebas primero | sí, en `/pair` | sí |
| G4: CI | sí | sí |
| Revisión por otro modelo | sí, `/revisar` | sí, más Seguridad y, en ALTO, Arquitecto |
| G5: integrar | el responsable | el responsable |

Reglas:
- El riesgo se decide **por historia, en G1**, y lo confirma el responsable. Un agente puede proponer subirlo; nunca bajarlo.
- Si el riesgo sube a mitad de camino, el trabajo se detiene y pasa al camino completo con lo ya hecho.
- En el camino corto, los criterios Dado / Cuando / Entonces viven en el issue y reemplazan a la spec y al `.feature`. Cada uno tiene una prueba automatizada o una verificación manual anotada en el PR.
- Un cambio de arquitectura siempre necesita ADR, así que no es riesgo BAJO.

Las skills son una adaptación de [hola-ai](https://github.com/nschurmann/hola-ai) (licencia MIT, en `.claude/skills/LICENSE-hola-ai`).

## Consecuencias
- Positivas: menos documentos y un solo PR por historia; el responsable ve resultados antes.
- Negativas y riesgos: un riesgo mal clasificado salta controles. Por ahora solo lo frenan el responsable y las instrucciones de las skills; falta un control automático en la CI.
- Negativas: `/pair` corre en el PC del responsable, con sus permisos, no en el contenedor aislado del orquestador.
- Qué haría revisar esta decisión: un incidente que venga de una historia BAJO, o que más de una de cada cinco historias suba de riesgo a mitad de camino.
