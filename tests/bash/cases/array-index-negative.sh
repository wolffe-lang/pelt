a[3]=three
a[8]=eight
printf '<%s,%s,%s>\n' "${a[-1]}" "${a[-2]}" "${a[-6]}"
a[-2]=seven
printf '<%s,%s>\n' "${a[7]}" "${a[-1]}"
