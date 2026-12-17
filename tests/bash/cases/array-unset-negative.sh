a=([4]=four [9]=nine)
unset 'a[-1]'
a+=(five)
printf '<%s,%s>\n' "${!a[*]}" "${a[*]}"
i=3
unset 'a[i+1]'
printf '<%s,%s>\n' "${!a[*]}" "${a[*]}"
