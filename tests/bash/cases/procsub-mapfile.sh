mapfile -t lines < <(printf 'red\n\nblue\n') || exit 91
child=$!
[ -n "$child" ] && wait "$child" || exit 91
printf 'mapfile-count=<%s>\n' "${#lines[@]}"
for line in "${lines[@]}"; do printf 'mapfile=<%s>\n' "$line"; done
