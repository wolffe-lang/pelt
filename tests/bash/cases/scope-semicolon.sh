a=(x y)
printf 'start\n'
printf '<%s>\n' "${a[]}"; printf 'same-line\n'
printf 'next-line status=%s\n' "$?"
