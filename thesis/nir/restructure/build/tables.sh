#!/bin/bash
# Подбор мест «Продолжение таблицы N»: служебная сборка с метками строк (MARK=1),
# find_breaks.py находит строки, начинающие новую страницу, результат пишется в layout.json
# (раздел split). Повторяется, пока места разрыва не перестанут меняться.
set -euo pipefail
cd "$(dirname "$0")"
export PATH=$HOME/.local/bin:/opt/homebrew/bin:/Applications/LibreOffice.app/Contents/MacOS:$PATH
PAGES=${1:-out/pages.json}
can_use_word() {
  [ "${RENDER:-}" != libreoffice ] && [ -d "/Applications/Microsoft Word.app" ] || return 1
  local c="$HOME/Library/Containers/com.microsoft.Word/Data/nir-build"
  mkdir -p "$c" 2>/dev/null && touch "$c/.probe" 2>/dev/null && rm -f "$c/.probe"
}
USE_WORD=0
if can_use_word; then
  USE_WORD=1
elif [ "${RENDER:-}" != libreoffice ] && [ -d "/Applications/Microsoft Word.app" ]; then
  echo "Предупреждение: доступ к контейнеру Microsoft Word ограничен системой (TCC), используется LibreOffice." >&2
fi
for i in 1 2 3 4 5; do
  OUT_DOCX=out/tables-mark.docx MARK=1 uv run -q --no-project --python 3.13 --with python-docx==1.1.2 --with docxcompose==1.4.0 --with "setuptools<81" --with pillow==12.0.0 python -W ignore build.py "$PAGES" >/dev/null
  if [ "$USE_WORD" = 1 ]; then
    bash word_pdf.sh out/tables-mark.docx out/tables-mark.pdf
  else
    soffice --headless --convert-to pdf --outdir out out/tables-mark.docx >/dev/null 2>&1
  fi
  new=$(uv run -q --no-project --python 3.13 --with pymupdf==1.26.5 python find_breaks.py out/tables-mark.pdf)
  rm -f out/tables-mark.docx out/tables-mark.pdf
  old=$(python3 -c 'import json;print(json.dumps(json.load(open("layout.json")).get("split",{}),ensure_ascii=False))')
  echo "проход $i: $new"
  python3 - "$new" <<'PY'
import json, sys
cfg = json.load(open("layout.json")); new = json.loads(sys.argv[1])
cfg["split"] = {k: v for k, v in sorted(new.items())}
open("layout.json", "w").write("{\n" + ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in cfg.items()) + "\n}\n")
PY
  [ "$new" = "$old" ] && { echo "места разрыва устойчивы"; exit 0; }
done
echo "Внимание: места разрыва таблиц не сошлись" >&2; exit 1
