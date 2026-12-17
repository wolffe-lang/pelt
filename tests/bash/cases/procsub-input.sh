printf 'literal=<%s>\n' '<(literal)' '>(literal)'
cat <(printf 'input=<ok>\n')
printf 'input-status=<%s>\n' "$?"
