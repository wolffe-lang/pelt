[[ pre-key=235-tail =~ (key)=([[:digit:]]+) ]]; match=$?
printf 'match=%s count=%s captures=<%s,%s,%s>\n' "$match" "${#BASH_REMATCH[@]}" "${BASH_REMATCH[0]}" "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}"
