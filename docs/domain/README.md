# Dominio (etapa 1)

Una carpeta por bounded context: `docs/domain/<contexto>/`.

| Archivo | Contenido |
|---|---|
| `glosario.md` | Lenguaje ubicuo: término, definición, ejemplo |
| `event-storming.md` | Eventos, comandos, actores, políticas y agregados (usa `docs/templates/event-storming.md`) |
| `context-map.puml` | Relaciones entre contextos (cliente/proveedor, ACL, kernel compartido) |
| `agregados.md` | Agregados, invariantes y eventos de dominio que emiten |

Se aprueba junto con la spec en **G2**.
