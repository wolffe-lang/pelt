v='one two *'
a[2]=$v
a[0]=first
printf '<%s>\n' "${a[2]}" 'a[2]=word' "$a"
a[2]=last
printf '<%s,%s>\n' "${a[0]}" "${a[2]}"
