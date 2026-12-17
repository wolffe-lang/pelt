[[ zaaaz =~ (a|aa)(a*) ]]; first=$?
printf 'first=%s match=<%s,%s,%s>\n' "$first" "${BASH_REMATCH[0]}" "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}"
[[ zaaaz =~ (aa|a)(a*) ]]; second=$?
printf 'second=%s match=<%s,%s,%s>\n' "$second" "${BASH_REMATCH[0]}" "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}"
[[ abcd =~ (a|ab)(c|bcd)(d*) ]]; priority=$?
printf 'priority=%s match=<%s,%s,%s,%s>\n' "$priority" "${BASH_REMATCH[0]}" "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}" "${BASH_REMATCH[3]}"
[[ abab =~ ^(ab)+$ ]]; repeat=$?
printf 'repeat=%s match=<%s,%s>\n' "$repeat" "${BASH_REMATCH[0]}" "${BASH_REMATCH[1]}"
