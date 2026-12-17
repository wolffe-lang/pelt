set -u
printf 'start\n'
printf '<%s>\n' "${#nope[1]}"; printf 'same-line\n'
printf 'next-line status=%s\n' "$?"
