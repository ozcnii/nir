#!/bin/bash
# Сборка отчёта НИР: DOCX и PDF в out/. Два прохода для номеров страниц в содержании.
set -euo pipefail
cd "$(dirname "$0")"
export PATH=$HOME/.local/bin:/opt/homebrew/bin:/Applications/LibreOffice.app/Contents/MacOS:$PATH
run() { uv run -q --no-project --python 3.13 --with python-docx==1.1.2 --with docxcompose==1.4.0 --with "setuptools<81" --with pillow==12.0.0 python -W ignore build.py "$@"; }

# PDF строится в Microsoft Word, если он установлен и доступен его контейнер (macOS TCC),
# иначе автоматически используется LibreOffice; RENDER=libreoffice принудительно выбирает LibreOffice.
can_use_word() {
  [ "${RENDER:-}" != libreoffice ] && [ -d "/Applications/Microsoft Word.app" ] || return 1
  local c="$HOME/Library/Containers/com.microsoft.Word/Data/nir-build"
  mkdir -p "$c" 2>/dev/null && touch "$c/.probe" 2>/dev/null && rm -f "$c/.probe"
}
if can_use_word; then
  pdf() { bash word_pdf.sh "$1" "$2"; }
else
  if [ "${RENDER:-}" != libreoffice ] && [ -d "/Applications/Microsoft Word.app" ]; then
    echo "Предупреждение: доступ к контейнеру Microsoft Word ограничен системой (TCC), используется LibreOffice." >&2
  fi
  pdf() {
    local src="$1" dst="$2"
    local base; base=$(basename "$src" .docx)
    soffice --headless --convert-to pdf --outdir out "$src" >/dev/null 2>&1
    [ "out/${base}.pdf" = "$dst" ] || mv "out/${base}.pdf" "$dst"
  }
fi

# Проход 1 идёт во временный pass1.docx, чтобы out/report.docx никогда не содержал «0» в содержании.
OUT_DOCX=out/pass1.docx run
pdf out/pass1.docx out/pass1.pdf
python3 pages.py out/pass1.pdf out/headings.json > out/pages.json
rm -f out/pass1.docx out/pass1.pdf

for i in 1 2; do
  STRICT_TOC=1 run out/pages.json
  pdf out/report.docx out/report.pdf
  python3 pages.py out/report.pdf out/headings.json > out/pages2.json
  if cmp -s out/pages.json out/pages2.json; then stable=1; break; fi
  mv out/pages2.json out/pages.json
done
[ "${stable:-0}" = 1 ] || echo "Внимание: номера страниц в содержании не сошлись, запустите make.sh ещё раз" >&2
pdfinfo out/report.pdf | grep Pages
uv run -q --no-project --python 3.13 --with pymupdf==1.26.5 python check_layout.py out/report.pdf
if [ "${1:-}" = "--publish" ]; then
  cp out/report.docx "../../Отчёт НИР — 7 семестр (переработанная редакция).docx"
  cp out/report.pdf "../../Отчёт НИР — 7 семестр (переработанная редакция).pdf"
  echo "Скопировано в thesis/nir/ (переработанная редакция)"
fi
