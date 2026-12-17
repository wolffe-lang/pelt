mapfile -t lines < <(printf 'red\n\nblue\n')
printf 'mapfile-count=<%s>\n' "${#lines[@]}"
for line in "${lines[@]}"; do printf 'mapfile=<%s>\n' "$line"; done
