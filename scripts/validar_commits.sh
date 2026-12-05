#!/usr/bin/env bash
# O pre-commit run --all-files não executa o hook de commit-msg.
# Este passo lê as mensagens do push ou do pull request e entrega
# cada uma ao mesmo conventional-pre-commit da esteira local.
set -euo pipefail

event_name="${GITHUB_EVENT_NAME:-}"
before="${BEFORE_SHA:-}"
head="${HEAD_SHA:-HEAD}"
base="${BASE_SHA:-}"

if [ "$event_name" = "pull_request" ]; then
  mapfile -t commits < <(git rev-list "${base}..${head}")
elif [ -z "$before" ] || [ "$before" = "0000000000000000000000000000000000000000" ]; then
  mapfile -t commits < <(git rev-list "$head")
else
  mapfile -t commits < <(git rev-list "${before}..${head}")
fi

if [ "${#commits[@]}" -eq 0 ]; then
  echo "Nenhum commit no intervalo."
  exit 0
fi

for sha in "${commits[@]}"; do
  arquivo="$(mktemp)"
  git log -1 --format=%B "$sha" > "$arquivo"
  echo "Validando ${sha}"
  uvx --from conventional-pre-commit conventional-pre-commit --strict \
    feat fix docs style refactor perf test build ci chore revert \
    "$arquivo"
  rm -f "$arquivo"
done
