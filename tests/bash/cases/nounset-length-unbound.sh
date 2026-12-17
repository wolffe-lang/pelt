set -u
printf 'start\n'
printf '<%s>\n' "${#nope}"; printf 'same-line\n'
printf 'next-line status=%s\n' "$?"
