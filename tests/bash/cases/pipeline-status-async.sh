code() { return "$1"; }
code 7 | true
python3 -I -B ./pipeline-order.py background &
printf 'during=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
bg=$!
: > release-background
wait "$bg"
printf 'waited=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
