set -u
printf 'start\n'
printf '<%s>\n' ${nope[@]} end; printf 'same-line\n'
printf '<%s>\n' ${nope[*]} end; printf 'same-line-2\n'
printf 'next-line status=%s\n' "$?"
