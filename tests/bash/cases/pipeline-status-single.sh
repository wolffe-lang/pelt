false | true
false
printf 'builtin=%s count=%s stages=<%s>\n' "$?" "${#PIPESTATUS[@]}" "${PIPESTATUS[*]}"
/usr/bin/true
printf 'external=%s count=%s stages=<%s>\n' "$?" "${#PIPESTATUS[@]}" "${PIPESTATUS[*]}"
