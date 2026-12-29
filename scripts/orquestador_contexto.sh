#!/usr/bin/env bash
# Decide qué rol corre y deja listo lo que necesita en .orquestador/.
#
#   gate:g1-ok ........................... Modelador, rama nueva
#   gate:g2-ok ........................... Arquitecto, rama nueva
#   corrida manual ....................... el rol de ROL_MANUAL, rama nueva
#   /especificar [decisiones] ............ Especificador, sobre la rama del PR
#   /corregir [dominio|spec|arquitectura] <cambios> ... el rol que hizo ese documento
#
# Variables: GH_TOKEN, REPO, NUMERO (issue o PR), COMENTARIO, ETIQUETA, ROL_MANUAL,
# DECISIONES (solo corrida manual), SHA_MAIN y GITHUB_OUTPUT.
# Los scripts son siempre los de main; de la rama del PR solo se traen documentos.
set -euo pipefail

CARPETA=.orquestador
DOMINIO=(docs/domain)
SPEC=(docs/specs features)
DISENO=(docs/architecture docs/adr api)

falla() {
  echo "motivo=$1" >>"$GITHUB_OUTPUT"
  echo "::error::$1"
  exit 1
}

commits() { git rev-list --count "origin/main..$base" -- "$@"; }

[[ "$NUMERO" =~ ^[0-9]+$ ]] || falla "número inválido."
mkdir -p "$CARPETA"
rol=${ROL_MANUAL:-modelador-dominio}
[ "$ETIQUETA" != gate:g2-ok ] || rol=arquitecto
issue=$NUMERO
base=$SHA_MAIN

if [ -n "$COMENTARIO" ]; then
  # El número del comentario es el del PR: el issue sale del nombre de su rama.
  rama=$(gh api "repos/$REPO/pulls/$NUMERO" \
    --jq 'select(.head.repo.full_name == .base.repo.full_name) | .head.ref')
  [[ "$rama" =~ ^agent/(modelador-dominio|arquitecto)/([0-9]+)$ ]] ||
    falla "este PR no es de dominio y spec ni de arquitectura. Para código usa /corregir codigo <cambios>."
  rol=${BASH_REMATCH[1]}
  issue=${BASH_REMATCH[2]}
  base=$(git rev-parse "origin/$rama")
  hay_spec=$(commits "${SPEC[@]}")

  if [[ "$COMENTARIO" =~ ^/especificar([[:space:]]+(.*))?$ ]]; then
    notas=${BASH_REMATCH[2]}
    [ "$rol" = modelador-dominio ] || falla "la spec va en el PR del dominio."
    [ "$hay_spec" -eq 0 ] || falla "la spec ya existe. Usa /corregir spec <cambios>."
    rol=especificador
    printf '%s\n' "$notas" >"$CARPETA/notas.txt"
  elif [[ "$COMENTARIO" =~ ^/corregir[[:space:]]+((dominio|spec|arquitectura)[[:space:]:]+)?(.+)$ ]]; then
    que=${BASH_REMATCH[2]}
    printf '%s\n' "${BASH_REMATCH[3]}" >"$CARPETA/correccion.txt"
    if [ -z "$que" ]; then
      que=arquitectura
      if [ "$rol" = modelador-dominio ]; then
        [ "$hay_spec" -eq 0 ] ||
          falla "este PR tiene dominio y spec. Escribe /corregir dominio <cambios> o /corregir spec <cambios>."
        que=dominio
      fi
    fi
    case "$rol:$que" in
      modelador-dominio:dominio) hechos=$(commits "${DOMINIO[@]}") ;;
      modelador-dominio:spec)
        [ "$hay_spec" -gt 0 ] || falla "todavía no hay spec. Usa /especificar."
        rol=especificador
        hechos=$hay_spec
        ;;
      arquitecto:arquitectura) hechos=$(commits "${DISENO[@]}") ;;
      *) falla "este PR no tiene $que." ;;
    esac
    [ "$hechos" -le 3 ] || falla "ya hubo 3 correcciones de $que. Decide tú cómo seguir."
  else
    falla "no entendí el comando. Usa /especificar o /corregir <cambios>."
  fi

  # Se guardan como un commit local: así lo que cambie después es solo del modelo.
  git diff -z --name-only --diff-filter=AM "origin/main...$base" -- \
    "${DOMINIO[@]}" "${SPEC[@]}" "${DISENO[@]}" |
    xargs -0 --no-run-if-empty git checkout "$base" --
  git -c user.name=orquestador -c user.email=orquestador@localhost \
    commit --quiet --allow-empty -m "estado de la rama"
else
  [[ "$rol" =~ ^(modelador-dominio|arquitecto)$ ]] || falla "ese rol no abre un PR."
  existe=$(gh api "repos/$REPO/git/matching-refs/heads/agent/$rol/$issue" \
    --jq "[.[] | select(.ref == \"refs/heads/agent/$rol/$issue\")] | length")
  [ "$existe" -eq 0 ] ||
    falla "la rama agent/$rol/$issue ya existe. Bórrala si quieres repetir la etapa."
  [ -z "$DECISIONES" ] || printf '%s\n' "$DECISIONES" >"$CARPETA/notas.txt"
fi

gh api "repos/$REPO/issues/$issue" >"$CARPETA/issue.json"
# Solo lo del dueño, con todas las páginas: un extraño no puede tapar sus comentarios.
gh api --paginate "repos/$REPO/issues/$issue/comments?per_page=100" \
  --jq '.[] | select(.author_association == "OWNER")' | jq -s . >"$CARPETA/comentarios.json"
jq -e '.state == "open" and ([.labels[].name] | contains(["tipo:idea", "gate:g1-ok"]))' \
  "$CARPETA/issue.json" >/dev/null ||
  falla "el issue #$issue debe estar abierto y tener tipo:idea y gate:g1-ok."
if [ "$rol" = arquitecto ]; then
  jq -e '[.labels[].name] | contains(["gate:g2-ok"])' "$CARPETA/issue.json" >/dev/null ||
    falla "el issue #$issue no tiene gate:g2-ok."
  compgen -G "docs/specs/SPEC-$(printf '%03d' "$((10#$issue))")-*.md" >/dev/null ||
    falla "la spec de #$issue no está en main. Integra primero el PR de dominio y spec, y repite la etapa 3."
fi

{
  echo "rol=$rol"
  echo "issue=$issue"
  echo "base=$base"
} >>"$GITHUB_OUTPUT"
echo "Rol: $rol. Issue: #$issue."
