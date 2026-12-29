#!/usr/bin/env bash
# Comprueba la GitHub App del orquestador: clave válida, permisos exactos e
# instalación limitada a este repo. No imprime la clave ni los tokens.
#
# Variables: ORQ_CLIENT_ID, ORQ_PRIVATE_KEY y REPO (dueño/nombre).
set -euo pipefail

API="${GITHUB_API_URL:-https://api.github.com}"
ESPERADOS='{"contents":"write","issues":"write","metadata":"read","pull_requests":"write"}'

falla() {
  echo "FALLA: $1" >&2
  exit 1
}

api() { # api <token> <método> <ruta> [json]
  curl -sS --fail-with-body -X "$2" "$API$3" \
    -H "Authorization: Bearer $1" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    ${4:+-d "$4"}
}

b64url() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }

[ -n "${ORQ_CLIENT_ID:-}" ] || falla "falta la variable ORQ_CLIENT_ID."
[ -n "${ORQ_PRIVATE_KEY:-}" ] || falla "falta el secreto ORQ_PRIVATE_KEY."

claves=$(grep -c -- '-----BEGIN' <<<"$ORQ_PRIVATE_KEY" || true)
[ "$claves" -eq 1 ] || falla "ORQ_PRIVATE_KEY debe tener una sola clave y tiene $claves."

# JWT de la App, válido por 5 minutos.
ahora=$(date +%s)
cabecera=$(printf '{"alg":"RS256","typ":"JWT"}' | b64url)
datos=$(printf '{"iat":%d,"exp":%d,"iss":"%s"}' "$((ahora - 60))" "$((ahora + 300))" "$ORQ_CLIENT_ID" | b64url)
firma=$(printf '%s.%s' "$cabecera" "$datos" |
  openssl dgst -sha256 -sign <(printf '%s\n' "$ORQ_PRIVATE_KEY") -binary | b64url) ||
  falla "la clave privada no se puede leer."
jwt="$cabecera.$datos.$firma"

app=$(api "$jwt" GET /app) || falla "GitHub rechazó la clave o el Client ID: $app"
echo "OK: la clave pertenece a la App '$(jq -r .slug <<<"$app")'."

instalaciones=$(api "$jwt" GET /app/installations)
total=$(jq length <<<"$instalaciones")
[ "$total" -eq 1 ] || falla "se esperaba 1 instalación de la App y hay $total."

permisos=$(jq -cS '.[0].permissions' <<<"$instalaciones")
[ "$permisos" = "$ESPERADOS" ] || falla "permisos distintos a los esperados.
  esperados: $ESPERADOS
  actuales:  $permisos"
echo "OK: permisos exactos (sin acceso a workflows)."

id=$(jq -r '.[0].id' <<<"$instalaciones")
token=$(api "$jwt" POST "/app/installations/$id/access_tokens" '{"permissions":{"metadata":"read"}}' | jq -r .token)
[ -z "${GITHUB_ACTIONS:-}" ] || echo "::add-mask::$token"
repos=$(api "$token" GET "/installation/repositories?per_page=100" | jq -c '[.repositories[].full_name]')
[ "$repos" = "[\"$REPO\"]" ] || falla "la App debe ver solo $REPO y ve: $repos"
echo "OK: instalada solo en $REPO."
echo "APP DEL ORQUESTADOR: OK"
