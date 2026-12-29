# Runbook: issue sev:1 de la Auditoría de main

**Disparador:** el workflow `Auditoría de main` abrió un issue `[Auditoría] Cambio en main sin PR`.
**Por qué importa:** si la protección de `main` está activa, este cambio debió ser imposible: alguien la quitó o cambió. Sin protección (repo privado en GitHub Free), esta alerta es la única señal de que algo entró sin pasar por G1 a G5.

## Pasos

1. **Identifica el cambio.** Abre el enlace "Cambios" del issue y mira quién hizo el push (`Autor del push`).
2. **¿Fuiste tú a propósito?** (por ejemplo, un arreglo urgente). Comenta el motivo en el issue, abre un PR de seguimiento que pase la CI y cierra el issue.
3. **¿No lo reconoces?**
   1. Revoca de inmediato el token o la clave que pudo usarse (Settings, Developer settings, tokens; y las claves del orquestador).
   2. Revierte el cambio con un PR: `git revert <sha>` en una rama `fix/auditoria-<sha>`.
   3. Revisa los workflows y `.agents/` del commit: son los archivos que darían más acceso a un atacante.
   4. Haz el post-mortem en `docs/postmortems/` (categoría de causa raíz: control de acceso).
4. **Falso positivo** (el PR existía pero GitHub tardó en asociarlo): re-ejecuta el workflow; si pasa, cierra el issue con ese comentario.
