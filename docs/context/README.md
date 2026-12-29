# Paquete de contexto

Lo que un humano o un agente necesita para dar soporte a un bounded context sin haber escrito su código. Una carpeta por contexto: `docs/context/<contexto>/`.

- `resumen.md`: qué hace, flujos principales, dependencias, dueños de datos.
- `mapa-de-codigo.md`: dónde vive cada caso de uso (generado).
- `decisiones.md`: enlaces a los ADR que aplican.
- `fallas-conocidas.md`: incidentes previos y cómo se diagnosticaron.

Lo mantiene el Guardián de contexto. El simulacro mensual comprueba que alcance para resolver un bug real.
