a=seed
a+=(one)
a[7]=seven
a+=(eight [2]=two three)
a+=()
printf '<%s>\n' "$a" "${a[1]}" "${a[2]}" "${a[3]}" "${a[7]}" "${a[8]}"
