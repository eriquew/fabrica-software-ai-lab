# Constitución Técnica — [Nombre del Proyecto]

Principios innegociables. Toda especificación, diseño, tarea y Pull Request debe cumplirlos. Una excepción solo es válida si queda registrada en un ADR aprobado por el responsable. Los frameworks que respaldan estos principios se adoptan por olas (ver `docs/frameworks.md`).

## Principios universales de la Fábrica

### Gobierno
1. **Spec primero y humano en el medio:** ningún agente escribe código sin dominio y spec aprobados en **G2** y diseño aprobado en **G3**. Nada llega a `main` sin **G5** ni a producción sin **G6**, ambos aprobados por el responsable. En riesgo BAJO, la aprobación de `/story` reemplaza a G2 y G3 (ADR 0004).
2. **Trazabilidad:** cada `RF-XX` de la spec tiene al menos un escenario Gherkin y una prueba automatizada. En el camino corto (ADR 0004), los criterios del issue reemplazan a la spec y al Gherkin. Cada decisión técnica relevante tiene un ADR.

### Dominio y arquitectura
3. **DDD:** el código usa el lenguaje ubicuo del glosario en `docs/domain/`. Cada bounded context es un módulo aislado.
4. **Arquitectura hexagonal:** el dominio no depende de frameworks, base de datos ni red. La infraestructura implementa puertos definidos por el dominio.
5. **Aislamiento modular:** los módulos no importan código interno entre sí; se comunican por interfaces públicas (`public.py` o contratos) o por eventos de dominio.
6. **Twelve-Factor:** configuración solo por variables de entorno, procesos sin estado, logs a stdout, mismo artefacto en test y producción.
7. **Observabilidad:** trazas, métricas y logs con OpenTelemetry desde el primer despliegue a un entorno (paso 4).

### Diseño de código
8. **SOLID, GRASP y Clean Code:** responsabilidades claras, bajo acoplamiento, nombres del dominio. Los patrones GoF se usan cuando resuelven un problema presente, no por anticipación.
9. **TDD:** primero el test que falla, luego el código. Todo bug se corrige con un test que lo reproduce.

### Seguridad y privacidad
10. **Cero secretos:** prohibido hardcodear credenciales, llaves o tokens. Todo cambio pasa escaneo de secretos, SAST y dependencias.
11. **Seguridad desde el diseño:** riesgo MEDIO y ALTO requiere threat model STRIDE aprobado en G3. Los requisitos de seguridad salen de OWASP ASVS (L1 para riesgo BAJO, L2 para MEDIO y ALTO).
12. **Cadena de suministro:** GitHub Actions fijadas por SHA, imágenes por digest, dependencias con lockfile. Ninguna herramienta nueva entra sin revisar sus avisos de seguridad.
13. **Privacidad de datos:** prohibido enviar datos personales o confidenciales a LLMs externos sin anonimización o política de retención cero. Para el resto se prioriza la calidad del modelo, aunque el proveedor pueda guardar los datos y entrenar con ellos. Si hay duda de que un dato sea privado, no se envía hasta que el responsable lo confirme.

### Agentes de IA
Los principios 15 y 16 aplican desde que el orquestador ejecuta agentes (paso 3c).

14. **Mínimo privilegio:** cada rol escribe solo en sus rutas (ver `AGENTS.md`), no tiene el token de GitHub ni secretos de producción.
15. **Evaluación antes de cambiar:** un cambio de prompt o de modelo de un rol se integra solo si su set de evaluación no empeora.
16. **Herramientas controladas:** solo servidores MCP de la lista permitida, fijados por versión y de solo lectura por defecto.

## Principios específicos del proyecto (completar al instanciar)
- **Identificador canónico / SSOT:** `[Ej. Código único de entidad]`
- **Reglas de negocio críticas (Poka-Yoke):** `[Ej. Catálogos cerrados, puertas bloqueantes]`
- **Cumplimiento normativo:** `[Ej. ISO 27001, LOPDP, GDPR, SOC 2]`
- **Nivel ASVS objetivo:** `[L1 | L2 | L3]`
