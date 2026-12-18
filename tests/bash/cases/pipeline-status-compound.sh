false | true
[[ x == y ]]
printf 'conditional=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
(( 2 ))
printf 'arithmetic=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
