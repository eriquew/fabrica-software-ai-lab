# Contexto: operacion-servicio

Bounded context técnico y genérico que expone la **ruta de vida** de un servicio para que el observador (monitoreo) sepa si el proceso está vivo.

- **Tipo:** subdominio genérico técnico, no de negocio.
- **Alcance (issue #14, gate G1):** solo **vida** (*liveness*): el proceso responde.
- **Fuera de alcance:** verificación de dependencias (*readiness*), reinicio automático de contenedores, OpenTelemetry, alertas, paneles, SLO, autenticación del endpoint y cualquier endpoint de negocio.
- **Datos:** públicos, con opacidad — la respuesta no expone versión, nombres de dependencias ni estado interno.
- **Reglas de contorno:** RD-1 opacidad, RD-2 independencia de dependencias, RD-3 sin efectos (ver `agregados.md` y `glosario.md`).
- **Sin agregados:** la vida de un proceso no tiene identidad, transición de estado ni invariante (ver `agregados.md`).
