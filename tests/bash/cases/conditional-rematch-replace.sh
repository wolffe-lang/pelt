BASH_REMATCH=(old old old old old)
[[ ax =~ ((a)x) ]]; first=$?
printf 'first=%s count=%s value=<%s,%s,%s> old4=%s\n' "$first" "${#BASH_REMATCH[@]}" "${BASH_REMATCH[0]}" "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}" "${BASH_REMATCH[4]+set}"
[[ 000 =~ 0+ ]]; second=$?
printf 'second=%s count=%s value=<%s> old1=%s\n' "$second" "${#BASH_REMATCH[@]}" "$BASH_REMATCH" "${BASH_REMATCH[1]+set}"
