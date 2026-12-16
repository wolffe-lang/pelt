operand=2
(( result = ($operand + 3) * 4 ))
printf 'computed=<%s>\n' "$result"
(( (result == 20) && (operand == 2) ))
printf 'grouped=<%s>\n' "$?"
