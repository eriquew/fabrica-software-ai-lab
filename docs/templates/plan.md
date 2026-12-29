# PLAN-NNN — [Nombre de la Funcionalidad]

- **Spec de referencia:** `docs/specs/SPEC-NNN-<nombre>.md`
- **Módulos impactados:** `backend/...`, `frontend/...`

## 1. Modelo de Datos y Seguridad
- Tablas, migraciones y políticas de acceso/aislamiento requeridas.

## 2. Contratos de API y Eventos
- Endpoints REST/OpenAPI, esquemas de validación y eventos asíncronos.

## 3. Fronteras Modulares y Decisiones Técnicas
- Interfaces públicas involucradas (verificando cero acoplamiento cruzado).

## 4. Estrategia de Pruebas
- Mapeo de pruebas unitarias, integración y seguridad contra `RF-01..RF-N`.

## 5. Observabilidad
- Logs, métricas y trazas de cada caso de uso, o por qué no hacen falta.

## 6. Dónde se resuelve cada requisito

| Requisito | Dónde se resuelve | Cómo se comprueba |
|---|---|---|
| `RF-01` | [módulo o componente] | [escenario o prueba] |
| `RNF-01` | ... | ... |

## 7. Tareas
Una por PR, de menos de 400 líneas. Entre todas cubren todos los RF.

- [ ] **T1:** [qué se construye] — *Cubre:* `RF-01` — *Verificable:* `[comando de prueba]`

## 8. Supuestos y datos sensibles
- [Supuestos, y qué datos sensibles se tratan o por qué no hay.]
