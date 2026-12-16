i=2
a[i++]=two
a[++i]=four
printf 'writes=%s:<%s,%s>\n' "$i" "${a[2]}" "${a[4]}"
v=${a[i--]}
printf 'post=%s:<%s>\n' "$i" "$v"
v=${a[--i]}
printf 'pre=%s:<%s>\n' "$i" "$v"
