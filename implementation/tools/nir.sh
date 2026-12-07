#!/bin/bash

# Запускает существующий локальный стенд НИРа на Mac через Kiri.

export PATH="$PATH:/Applications/Kiri.app/Contents/Resources/bin"

docker_cli=(docker --context kiri)

fail() {
  printf '%s\n' "$1" >&2
  exit 1
}

wait_for() {
  local attempt
  for ((attempt = 0; attempt < 45; attempt++)); do
    "$@" >/dev/null 2>&1 && return 0
    sleep 1
  done
  return 1
}

mode=${1:-open}
case "$mode" in
  -h|--help)
    cat <<EOF
Открыть каталог
  bash "$0"

Собрать одно объявление по ссылке
  bash "$0" collect 'URL'

Собрать до 5 карточек продажи квартир с Циана в Самарской области
  bash "$0" collect --source cian --region 68 --property-type apartment --deal sale --max-cards 5

Все параметры сбора
  bash "$0" collect --help
EOF
    exit 0
    ;;
  open) ;;
  collect)
    shift
    (( $# > 0 )) || fail "Укажите ссылку или параметры сбора. Пример: bash \"$0\" collect URL"
    ;;
  *) fail "Неизвестная команда. Справка — bash \"$0\" -h" ;;
esac

command -v docker >/dev/null || fail 'Docker не найден. Проверьте, установлен ли Kiri.'

implementation_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd) || exit 1
compose_cli=("${docker_cli[@]}" compose --project-name nir-catalog
    --env-file "$implementation_dir/.env.nir" -f "$implementation_dir/compose.yaml")

if ! "${docker_cli[@]}" info >/dev/null 2>&1; then
  printf '%s\n' 'Запускаю Kiri…'
  open -gj -a Kiri || fail 'Не удалось открыть Kiri.'
  wait_for "${docker_cli[@]}" info || fail 'Kiri не запустился. Проверьте его окно.'
fi

printf '%s\n' 'Проверяю, что НИР запущен…'
"${compose_cli[@]}" up -d --wait --no-build || fail 'Не удалось запустить стенд НИРа.'
app_address=$("${compose_cli[@]}" port app 8000) ||
  fail 'Не удалось определить адрес каталога.'
catalog_url="http://$app_address/catalog/"
wait_for curl --noproxy 127.0.0.1 -fsS --max-time 2 "$catalog_url" ||
  fail 'Сайт НИРа не ответил.'

if [[ "$mode" == 'collect' ]]; then
  exec "${compose_cli[@]}" exec app python -m app.manage collect "$@"
fi

open "$catalog_url" || fail 'Не удалось открыть каталог в браузере.'
