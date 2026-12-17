[[ b =~ ^(a)?(b)(c*)$ ]]; match=$?
printf 'match=%s count=%s optional=%s:<%s> empty=%s:<%s> middle=<%s>\n' "$match" "${#BASH_REMATCH[@]}" "${BASH_REMATCH[1]+set}" "${BASH_REMATCH[1]-missing}" "${BASH_REMATCH[3]+set}" "${BASH_REMATCH[3]-missing}" "${BASH_REMATCH[2]-missing}"
