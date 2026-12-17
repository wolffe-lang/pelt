printf 'literal=<%s>\n' '<(literal)' '>(literal)'
cat <(printf 'input=<ok>\n')
status=$?
child=$!
[ -n "$child" ] && wait "$child" || exit 91
printf 'input-status=<%s>\n' "$status"
