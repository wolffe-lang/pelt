a=(x y z)
printf '<%s,%s,%s>\n' "$a" "${a[1]}" "${a[2]}"
a[9]=old
a=([3]=x y)
printf '<%s,%s,%s,%s>\n' "$a" "${a[3]}" "${a[4]}" "${a[9]}"
a=()
printf 'cleared=<%s>\n' "${a[3]}"
