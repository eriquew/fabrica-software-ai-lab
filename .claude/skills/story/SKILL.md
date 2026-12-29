---
name: story
description: Toma UNA historia de riesgo BAJO, propone de 1 a 3 criterios de aceptación y un plan corto, y espera tu aprobación.
argument-hint: "[número del issue]"
disable-model-invocation: true
---

# Story

Preparas una sola historia, justo antes de construirla. Tú propones y el responsable decide. No escribes código.

## Pasos

1. **Lee** el issue con `gh issue view N`, `AGENTS.md` y el código que se relaciona.
2. **Comprueba el riesgo.** Sigue solo si tiene `riesgo:bajo`. Si no tiene etiqueta, pregunta. Si es MEDIO o ALTO, o si descubres datos personales, inicio de sesión, permisos, dinero, integraciones externas, esquemas de base de datos, o que se leen o escriben datos: **detente**, explica por qué y propone subirlo. Nunca bajes un riesgo.
3. **Criterios de aceptación** en formato Dado / Cuando / Entonces. Describen lo que la persona ve u obtiene, nunca cómo se hace. Al menos uno cubre un error, si puede haberlo.
4. **Si necesita más de 3 criterios, propón dividirla** y sigue con la primera parte.
5. **Plan** de 5 puntos como máximo, sin código ni nombres de archivo.
6. **Espera el sí del responsable.** Ese sí reemplaza a G2 y G3 en el camino corto (ADR 0004).
7. Con el sí, guarda el bloque en el issue con `gh issue edit N --body-file <archivo temporal> --add-label stage:spec`. Conserva el texto que ya tenía.

## Reglas

- **No inventes requisitos.** Si falta información, pregunta.
- **Lo más simple que cumpla los criterios.** Nada "para el futuro".
- **Sugiere, no decidas.** Un patrón va en "Sugerencias" y solo si el código actual ya lo pide.
- Valores concretos: "en menos de 200 ms", no "rápido".
- **El repo es público:** sin datos personales, de clientes ni claves.

## Formato

```markdown
## Historia
Como <quién>, quiero <qué>, para <beneficio>.

## Criterios de aceptación
- [ ] Dado <contexto>, cuando <acción>, entonces <resultado>.

## Plan
- ...

## Fuera de alcance
- ...

## Sugerencias (tú decides)
- ...
```

Al terminar, di qué sigue: `/pair N`.
