a=(x y)
( printf '<%s>\n' "${a[]}"; printf 'inside-same-line\n'
  printf 'inside-later-line\n' ); printf 'after-subshell status=%s\n' "$?"
printf 'next-line status=%s\n' "$?"
