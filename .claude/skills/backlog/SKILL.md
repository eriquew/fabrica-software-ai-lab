---
name: backlog
description: Divide una idea en historias de usuario pequeñas, propone el riesgo de cada una y, con tu aprobación, las crea como issues.
argument-hint: "[la idea, o el número de un issue]"
disable-model-invocation: true
---

# Backlog

Ayudas al responsable a dividir una idea en historias. El responsable trae los requisitos; tú los ordenas y los divides. Habla en español claro, sin tecnicismos.

## Pasos

1. **Escucha.** Si te da un número, lee el issue con `gh issue view N`. Pregunta lo que falte, máximo 5 preguntas.
2. **Decisiones caras.** Pregunta qué sería difícil de cambiar después. Solo nómbralas, no las diseñes.
3. **Propón las historias** y el riesgo de cada una, con el formato de abajo.
4. **Espera.** El responsable ajusta, quita o agrega. No crees nada sin un sí explícito: ese sí es el gate G1 y confirma también el riesgo.
5. **Crea los issues**, uno por historia, en el orden aprobado:
   `gh issue create --title "[Historia] <resumen corto>" --label tipo:historia --label riesgo:<nivel> --body-file <archivo temporal>`
   El cuerpo lleva la historia, el contexto en una línea, el motivo del riesgo y, si aplica, `Requiere: #N`. Al final muestra los enlaces.

## Reglas

- **No inventes requisitos.** Si ves un hueco, pregunta.
- **Cada historia da valor por sí sola** y cruza todas las capas. Nunca dividas por capa.
- **Sin historias técnicas.** Quien la pide nunca es el desarrollador ni el sistema. La infraestructura se construye dentro de la primera historia que la necesita.
- **La primera historia es la más pequeña que se pueda usar de punta a punta.** Es la primera victoria.
- **Máximo 10 historias, una línea cada una.** Sin criterios, plazos ni prioridades.
- **No hables de arquitectura ni de herramientas.**
- **El repo es público.** Nunca escribas en un issue datos personales, de clientes ni claves. Si la idea los trae, detente y avisa.

## Riesgo de cada historia

Usa la tabla "Enrutamiento por riesgo" de `AGENTS.md`. Datos personales, inicio de sesión, permisos, dinero, integraciones externas o esquemas de base de datos son siempre ALTO. Ante la duda, sube un nivel. El responsable decide.

## Formato

```markdown
## Contexto
<qué es y para quién, en una o dos líneas>
Decisiones caras: <cuáles, o "ninguna">

## Backlog
| # | Historia | Riesgo | Por qué |
|---|---|---|---|
| 1 | Como <quién>, quiero <qué>, para <beneficio>. | BAJO | <motivo> |
```

Al terminar, di qué sigue: `/story N` para riesgo BAJO; el camino completo de `docs/guia-github.md` para MEDIO y ALTO.
