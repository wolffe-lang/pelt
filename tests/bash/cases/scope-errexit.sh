set -e
a=(x y)
case $- in *e*) printf 'errexit on\n' ;; esac
printf '<%s>\n' "${a[]}"; printf 'same-line\n'
printf 'next-line status=%s\n' "$?"
