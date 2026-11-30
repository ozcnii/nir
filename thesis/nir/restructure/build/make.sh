#!/bin/bash
# Сборка отчёта НИР: DOCX и PDF в out/. Два прохода для номеров страниц в содержании.
set -euo pipefail
cd "$(dirname "$0")"
export PATH=$HOME/.local/bin:/opt/homebrew/bin:/Applications/LibreOffice.app/Contents/MacOS:$PATH
run() { uv run -q --no-project --python 3.13 --with python-docx==1.1.2 --with docxcompose==1.4.0 --with "setuptools<81" --with pillow==12.0.0 python -W ignore build.py "$@"; }
# PDF строится в Microsoft Word, если он установлен (разбивка страниц совпадает с DOCX в Word),
# иначе в LibreOffice; RENDER=libreoffice принудительно выбирает LibreOffice.
if [ "${RENDER:-}" != libreoffice ] && [ -d "/Applications/Microsoft Word.app" ]; then
  pdf() { bash word_pdf.sh out/report.docx out/report.pdf; }
else
  pdf() { soffice --headless --convert-to pdf --outdir out out/report.docx >/dev/null 2>&1; }
fi
run; pdf
python3 pages.py out/report.pdf out/headings.json > out/pages.json
for i in 1 2; do
  run out/pages.json; pdf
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
