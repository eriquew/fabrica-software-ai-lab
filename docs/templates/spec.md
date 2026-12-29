# SPEC-NNN — [Nombre de la Funcionalidad]

- **Issue / Historia:** US-XX
- **Nivel de Riesgo:** [BAJO | MEDIO | ALTO]
- **Impacto Seguridad / Privacidad:** [Sí / No — detallar si toca PII, permisos o auditoría]

## 1. Contexto y Objetivo
[Qué problema resuelve y por qué aporta valor. Sin mencionar código ni arquitectura.]

## 2. Requisitos Funcionales (Notación EARS)
- **RF-01 (Ubicuo):** El sistema debe ...
- **RF-02 (Evento):** Cuando [disparador], el sistema debe ...
- **RF-03 (No deseado):** Si [condición de error/bloqueo], entonces el sistema debe ...

## 3. Requisitos No Funcionales y Casos Límite
- **RNF-01:** [Rendimiento, seguridad, auditoría, SLA]
- **Caso límite 1:** ...

## 4. Criterios de Aceptación (Gherkin — Flujos Críticos y TDD)
~~~gherkin
Escenario: [Nombre del escenario vinculado a RF-XX]
  Given [contexto inicial con datos concretos]
  When [acción o evento]
  Then [resultado verificable esperado]
~~~

## 5. Fuera de Alcance (Explícito)
- [Qué NO se construirá en esta iteración]
