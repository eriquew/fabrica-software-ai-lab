# 0002. Contrato de respuesta de la ruta de vida

- **Estado:** Propuesto
- **Fecha:** 2026-12-26
- **Decisores:** el responsable (aprueba), Arquitecto (propone)

## Contexto y problema

RF-05 exige que la respuesta no exponga versión, nombres de dependencias ni estado interno; el glosario (RD-1) da el ejemplo `{ "estado": "vivo" }`. Hay que decidir el cuerpo, el código de estado y si hay autenticación del endpoint.

## Opciones consideradas

1. HTTP 200 con cuerpo JSON `{ "estado": "vivo" }`, sin autenticación (propuesta).
2. HTTP 204 No Content, sin cuerpo, sin autenticación.
3. Status quo: sin endpoint de vida.

## Decisión

Elegimos la **opción 1** porque el glosario la define como canónica, un cuerpo explícito facilita las pruebas automatizadas (RF-05: el cuerpo solo contiene el estado "vivo") y el código 200 comunica éxito al observador. No hay autenticación (RF-01) y no hay campos de versión ni dependencias (RD-1).

## Consecuencias

- Positivas: opacidad total, fácil de probar, sin superficie de autenticación que mantener (riesgo BAJO, ASVS L1).
- Negativas y riesgos: el observador no distingue «vivo» de «responde lento» más allá del código HTTP; el umbral de 200 ms (RNF-01) es un punto de partida, no una línea base.
- Qué haría revisar esta decisión: que el responsable exija un cuerpo distinto, que se agregue versión por requisito de soporte, o que se añada autenticación (cambiaría el nivel de riesgo).
