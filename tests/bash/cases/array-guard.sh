set -u
a=([4]='')
printf '<%s>\n' "${a[2]-d}" "${a[4]-d}" "${a[4]:-d}" "${a[4]+y}" "${a[4]:+y}"
printf '<%s>\n' "${a[2]=two}" "${a[4]:=four}"
printf '<%s,%s>\n' "${!a[*]}" "${a[*]}"
( printf '%s\n' "${a[9]?missing}" )
printf 'error=%s\n' "$?"
