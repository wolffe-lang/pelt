set -u
a=([1]='')
printf 'present=<%s>\n' "${a[1]}"
printf 'missing=<%s>\n' "${a[2]}"
printf 'continued\n'
