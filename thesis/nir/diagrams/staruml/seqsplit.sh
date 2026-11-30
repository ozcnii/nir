# usage: Z=3 OUT=dir bash seqsplit.sh cut1 [cut2 ...]  -> umlE7_sequence_search_N.png
export PATH=/opt/homebrew/bin:$PATH
S="/tmp/Поиск жилья.svg"; Z=${Z:-1.2}; OUT=${OUT:-/tmp}
W=$(grep -o "<svg[^>]*>" "$S" | sed -E "s/.*width=\"([0-9]+)\".*/\1/")
H=$(grep -o "<svg[^>]*>" "$S" | sed -E "s/.*height=\"([0-9]+)\".*/\1/")
prev=0; n=1
for c in "$@" $H; do
  h=$((c-prev))
  perl -pe "s|<svg version=\"1.1\" ([^>]*) width=\"$W\" height=\"$H\">|<svg version=\"1.1\" \$1 width=\"$W\" height=\"$h\" viewBox=\"0 $prev $W $h\">|" "$S" > /tmp/seqp$n.svg
  rsvg-convert -z $Z -b white /tmp/seqp$n.svg -o "$OUT/umlE7_sequence_search_$n.png"
  prev=$c; n=$((n+1))
done
