# Agregados — operacion-servicio

**No hay agregados en este contexto.**

**Motivo:** la vida de un proceso no tiene identidad, no transita entre estados modelados por el dominio y no tiene invariantes de negocio que proteger. Modelar un agregado `EstadoDeSalud` forzaría a construir estado mutable en el servicio (contrario al principio 6 de Twelve-Factor: procesos sin estado) y empujaría la etapa 4 a construir algo que la idea no necesita.

**Reglas de contorno (no son invariantes de agregado):**

- **RD-1 Opacidad:** la respuesta de la ruta de vida no expone versión, nombres de dependencias ni estado interno.
- **RD-2 Independencia de dependencias:** la comprobación de vida no consulta bases de datos, caché ni servicios externos.
- **RD-3 Sin efectos:** la petición de vida no tiene efectos secundarios; no escribe ni muta estado.

**Eventos de dominio:** ninguno. `VidaConfirmada` y `SondaFallida` (ver `event-storming.md`) son observaciones efímeras del observador, no eventos que emita un agregado.
