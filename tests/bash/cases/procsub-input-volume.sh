payload=x
n=0
while [ "$n" -lt 21 ]; do
    payload=$payload$payload
    n=$((n + 1))
done
wc -c < <(printf '%s' "$payload") > count || exit 91
child=$!
[ -n "$child" ] && wait "$child" || exit 91
read -r size < count || exit 91
rm -f count
printf 'large-bytes=<%s>\n' "$size"
