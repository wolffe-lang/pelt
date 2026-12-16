a[0]=zero
( printf '%s\n' "${a[1/0]}"; printf 'continued\n' )
printf 'division=%s\n' "$?"
( printf '%s\n' "${a[08]}"; printf 'continued\n' )
printf 'octal=%s\n' "$?"
