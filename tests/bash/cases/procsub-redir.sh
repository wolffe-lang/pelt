count=0
collect() {
    while IFS= read -r part; do
        printf 'row=<%s,%s>\n' "$1" "$part"
        count=$((count + 1))
    done < <(printf 'a\nb\n')
    child=$!
    [ -n "$child" ] && wait "$child" || exit 91
}
for n in one two; do collect "$n"; done
printf 'loop-count=<%s>\n' "$count"
