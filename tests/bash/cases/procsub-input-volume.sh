payload=x
n=0
while [ "$n" -lt 21 ]; do
    payload=$payload$payload
    n=$((n + 1))
done
size=$(wc -c < <(printf '%s' "$payload"))
set -- $size
printf 'large-bytes=<%s>\n' "$1"
