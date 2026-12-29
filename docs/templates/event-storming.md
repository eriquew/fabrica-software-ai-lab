# Event Storming — [Bounded context]

Versión escrita del taller. Ordena de izquierda a derecha en el tiempo.

| # | Actor | Comando | Agregado | Evento de dominio (pasado) | Política (cuando X, entonces Y) | Sistema externo |
|---|---|---|---|---|---|---|
| 1 | Cliente | Registrar pedido | Pedido | PedidoRegistrado | Cuando PedidoRegistrado, reservar stock | — |

## Puntos calientes (dudas, conflictos)
- ...

## Límites propuestos de bounded context
- ...
