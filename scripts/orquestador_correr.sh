#!/usr/bin/env bash
# Corre un rol que escribe documentos y valida lo que entrega. Si algo falla, el siguiente
# intento recibe el error y corrige sobre los mismos archivos. Máximo 3 intentos.
#
# Variables: ROL, CLAVE_OPENROUTER, PLANTUML_JAR y GITHUB_OUTPUT. OPENCODE cambia el binario.
set -euo pipefail

CARPETA=.orquestador
OPENCODE="${OPENCODE:-.github/orquestador/node_modules/@opencode/cli-linux-x64/bin/opencode}"
clave=$CLAVE_OPENROUTER
unset CLAVE_OPENROUTER # solo OpenCode la recibe

pedido=$(<"$CARPETA/pedido.txt")
motivo=""
for intento in 1 2 3; do
  echo "Intento $intento de 3"
  texto=$pedido
  [ -z "$motivo" ] || texto="$pedido

ATENCIÓN: un intento anterior dejó archivos en el disco, pero falló: $motivo
Revisa lo que ya escribiste, corrige ese error y completa lo que falte."

  # Cada intento empieza su propio registro: el resumen debe salir del último.
  set +e
  OPENROUTER_API_KEY=$clave timeout 540 "$OPENCODE" run \
    --standalone --archived --format json --title "$ROL" \
    --agent "$ROL" --model "$(<"$CARPETA/modelo.txt")" \
    "$texto" </dev/null |
    tee "$CARPETA/eventos.jsonl" |
    uv run scripts/orquestador_intake.py seguir
  estado=${PIPESTATUS[0]}
  set -e

  if [ "$estado" -ne 0 ]; then
    motivo=$(uv run scripts/orquestador_intake.py motivo "$CARPETA")
  elif salida=$(uv run scripts/orquestador_documentos.py empaquetar "$CARPETA"); then
    echo "$salida"
    exit 0
  else
    motivo=$(tail -n 1 <<<"$salida")
    motivo=${motivo#FALLA: }
    motivo=${motivo:-error interno al validar, ver el registro}
  fi
  echo "::warning::Intento $intento: $motivo"
done

echo "motivo=$motivo (después de 3 intentos)" >>"$GITHUB_OUTPUT"
exit 1
