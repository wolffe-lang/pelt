a=(x y)
v=$(printf '<%s>\n' "${a[]}"; printf 'inside-same-line\n'
printf 'inside-later-line\n'); printf 'same-line status=%s v=[%s]\n' "$?" "$v"
printf 'next-line status=%s\n' "$?"
