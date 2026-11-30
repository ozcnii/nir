#!/bin/bash
# PDF из DOCX средствами Microsoft Word (macOS): bash word_pdf.sh in.docx out.pdf
# Word работает в песочнице, поэтому файлы проходят через его каталог данных.
set -euo pipefail
C="$HOME/Library/Containers/com.microsoft.Word/Data/nir-build"
mkdir -p "$C"
cp "$1" "$C/in.docx"
rm -f "$C/out.pdf"
osascript >/dev/null <<OSA
tell application "Microsoft Word"
  set d to open (POSIX file "$C/in.docx")
  delay 5
  repeat 60 times
    try
      set d to active document
      exit repeat
    end try
    delay 1
  end repeat
  save as d file name "$C/out.pdf" file format format PDF
  close d saving no
end tell
OSA
cp "$C/out.pdf" "$2"
