# SPEC-014 — Ruta de vida del servicio

- **Issue / Historia:** #14
- **Nivel de Riesgo:** BAJO
- **Impacto Seguridad / Privacidad:** No — datos públicos; respuesta opaca sin versión, nombres de dependencias ni estado interno
- **Nivel ASVS:** L1

## 1. Contexto y Objetivo

Cuando un servicio está desplegado, el monitoreo y el balanceador no tienen un punto rápido que confirme si el proceso sigue en ejecución. Esta spec define la ruta de vida: un punto de acceso fijo, sin autenticación, que responde solo si el proceso está vivo, sin consultar dependencias, sin exponer estado interno y sin efectos secundarios. El observador (fuera de alcance de este issue) decide qué hace con el silencio.

## 2. Requisitos Funcionales (Notación EARS)

- **RF-01 (Ubicuo):** El sistema debe exponer una ruta de vida fija, accesible sin autenticación, que indique si el proceso está en ejecución.
- **RF-02 (Evento):** Cuando el observador consulta la ruta de vida y el proceso está en ejecución, el sistema debe responder con éxito e indicar que está vivo.
- **RF-03 (Estado):** Mientras el proceso esté en ejecución, el sistema debe responder con éxito a cada petición de vida.
- **RF-04 (No deseado):** Si el proceso no está en ejecución, entonces el sistema no debe responder con éxito a la petición de vida.
- **RF-05 (Ubicuo):** El sistema debe responder a la petición de vida sin exponer versión, nombres de dependencias ni estado interno.
- **RF-06 (Ubicuo):** El sistema debe verificar la vida sin consultar bases de datos, caché ni servicios externos.
- **RF-07 (Ubicuo):** El sistema debe responder a la petición de vida sin efectos secundarios ni mutaciones de estado.

## 3. Requisitos No Funcionales y Casos Límite

- **RNF-01 (rendimiento):** La ruta de vida responde en menos de 200 ms en el 95 % de las consultas. Punto de partida, no línea base de medición.
- **RNF-02 (seguridad):** Riesgo BAJO, ASVS L1; datos públicos; opacidad según RD-1.
- **Caso límite 1:** El proceso está en ejecución pero no responde dentro del umbral de tiempo; sigue vivo y el tiempo máximo de espera lo define el observador.
- **Caso límite 2:** Se repiten peticiones de vida muchas veces; el proceso sigue en ejecución y su estado no cambia.

## 4. Criterios de Aceptación (Gherkin — Flujos Críticos y TDD)

Ver `features/operacion-servicio/ruta-de-vida.feature`.

Escenarios:
- Servicio vivo responde con éxito sin autenticación — @RF-01, @RF-02
- Cien consultas, al menos noventa y cinco responden en menos de doscientos milisegundos — @RF-02
- Consultas repetidas mientras está vivo siempre responden con éxito — @RF-03
- Proceso caído no responde con éxito (silencio) — @RF-04, @error
- Respuesta opaca solo estado vivo — @RF-05
- Vida independiente de la base de datos — @RF-06
- Petición de vida sin efectos secundarios — @RF-07

## 5. Fuera de Alcance (Explícito)

- Detección de caídas en menos de 1 minuto (pasa al issue de plataforma).
- Verificación de dependencias (readiness).
- Reinicio automático de contenedores.
- OpenTelemetry (trazas, métricas y logs).
- Alertas, paneles y SLO.
- Autenticación del endpoint.
- Endpoints de negocio.
- Intervalo de sonda y umbral de fallos tolerados (parámetros del observador, fuera de este contexto).

## Preguntas abiertas / por definir

- Qué servicio expondrá primero la ruta de vida: hoy no existe servicio desplegado en el repo.
- Nombre concreto de la ruta: el glosario fija "vida"; el título del issue propone otra forma. Decide el Arquitecto en la etapa 3.
- Prioridad: pendiente de fijar por el responsable.
