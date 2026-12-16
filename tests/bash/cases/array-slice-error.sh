a=(one two)
printf 'before\n'
printf '<%s>\n' "${a[@]:0:-1}"
printf 'continued\n'
