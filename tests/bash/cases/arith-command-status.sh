(( 3 ))
printf 'nonzero=<%s>\n' "$?"
(( 0 ))
printf 'zero=<%s>\n' "$?"
value=7
(( value += 5 ))
printf 'assigned-status=<%s>\n' "$?"
printf 'value=<%s>\n' "$value"
