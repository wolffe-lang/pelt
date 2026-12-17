a=(x y)
trap 'printf "trap status=%s\n" "$?"; printf "<%s>\n" "${a[]}"; printf "trap-same-line\n"
printf "trap-later-line status=%s\n" "$?"' EXIT
printf 'body\n'
exit 3
