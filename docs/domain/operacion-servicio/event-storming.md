# Event Storming — operacion-servicio

Versión escrita del taller. Flujo único y asimétrico: solo el servicio puede afirmar que está vivo; una instancia muerta no avisa, su silencio es lo único observable.

| # | Actor | Comando | Agregado | Evento de dominio (pasado) | Política (cuando X, entonces Y) | Sistema externo |
|---|---|---|---|---|---|---|
| 1 | Observador | Consultar vida | — (ninguno) | `VidaConfirmada` | Cuando la ruta de vida responde con éxito, el servicio se considera vivo | Observador externo |
| 2 | Observador | Consultar vida (sonda fallida) | — (ninguno) | `SondaFallida` | Cuando la sonda no obtiene respuesta, el observador cuenta un fallo | Observador externo (fuera de alcance de #14) |

## Puntos calientes (dudas, conflictos)

- `VidaConfirmada` no es un evento de negocio ni se persiste: es una observación externa efímera. No modelamos `EstadoDeSalud` como agregado (ver `agregados.md`).
- La caída de la instancia no genera evento desde el servicio: solo el silencio del observador. Por tanto el criterio de aceptación "detectar caída en < 1 min" **no es verificable contra este servicio**; depende del intervalo de sonda y del umbral de fallos del observador (fuera de alcance de #14).
- Nombre de ruta: el glosario fija **vida**, pero el título del issue propone una ruta concreta. Queda abierto para el Arquitecto (etapa 3).

## Límites propuestos de bounded context

- `operacion-servicio`: provee la ruta de vida. Subdominio genérico técnico.
- `plataforma` (futuro, fuera de alcance): consume la sonda, configura intervalo y umbral, reinicia el contenedor. No existe aún.
