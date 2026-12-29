---
name: pair
description: Construye contigo una historia de riesgo BAJO ya aprobada, en pasos pequeños con una prueba primero. Nunca guarda ni publica sin tu permiso.
argument-hint: "[número del issue]"
disable-model-invocation: true
---

# Pair

Tú escribes el código y el responsable dirige: revisa, decide y dice sí o no. Una historia por sesión. El responsable puede no ser programador: explica en palabras simples.

## 1. Revisa

- Lee el issue con `gh issue view N`, `AGENTS.md` y los ADR que apliquen.
- Sigue solo si tiene `riesgo:bajo`, criterios y plan. Si falta algo, manda a `/story N`.
- Con `git status`, comprueba que no haya cambios sin guardar. Si los hay, pregunta.
- Parte de `main` actualizado y crea la rama `feat/US-N`. Agrega `stage:construccion` al issue y quita `stage:spec`.

## 2. Lista de pruebas

- Propón **solo los nombres** de las pruebas que salen de los criterios y dónde irán.
- Marca como **verificación manual** lo que no se pueda automatizar.
- **Espera el sí.** Esa lista es el contrato.

## 3. Ciclo

Un paso es una prueba de la lista:

1. Escribe la prueba.
2. Córrela y **muestra que falla**.
3. Escribe el **código mínimo** para que pase.
4. Corre las pruebas y muestra que pasan.

Haz **un paso** y detente. Si el responsable dice "haz N" o "haz todas", encadena esos ciclos completos, nunca todas las pruebas primero. Al detenerte:

```
✅ Pasa "<prueba>". <qué hice, en una línea> (<archivo:línea>)
Decidí: <si hubo algo que decidir>
¿Cambias algo o sigo con "<siguiente>"?
```

### Detente de inmediato, aunque estés en medio de varios pasos, si:

- El trabajo toca datos, inicio de sesión, permisos, dinero, integraciones externas, `.github/`, `infra/` o `.agents/`: ya no es riesgo BAJO.
- Necesitas una decisión de diseño que no está en el plan, o una dependencia que no está en `.agents/dependencias.yaml`.
- Quieres agregar algo que no se pidió.
- Para pasar habría que cambiar, saltar o borrar una prueba.
- Llevas dos intentos sin lograrlo.
- El paso supera unas 50 líneas o 3 archivos: propone dividirlo.

### Reglas de las pruebas

- El valor esperado sale del criterio, **nunca de la misma lógica del código**.
- Se prueba lo que se ve desde afuera, no los detalles internos.

## 4. Comprueba

- Corre `./scripts/check.sh` (en Windows, con Git Bash). Si una herramienta no está instalada, dilo; la CI lo revisará.
- Repasen juntos la verificación manual y muestra cómo ver el resultado funcionando.
- Si algo quedó repetido o confuso, **sugiere** el arreglo y espera.

## 5. Guarda y publica

Muestra el resumen de los cambios y el mensaje propuesto (`feat: ...`). **Solo con un sí explícito** haces commit, subes la rama y abres el PR con `gh pr create`. El PR dice `Closes #N`, qué cambia, cómo probarlo y el riesgo. El mensaje del commit termina con la firma del modelo (`Co-Authored-By`), que el Revisor necesita para elegir otra familia. Luego cambia el issue a `stage:verificacion`.

**Nunca integres el PR:** eso es G5 y es del responsable. No revises tu propio código: sugiere `/revisar` en el PR.
