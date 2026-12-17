[[ abcdefghijk =~ ^(a)(b)(c)(d)(e)(f)(g)(h)(i)(j)(k)$ ]]; match=$?
printf 'match=%s count=%s slots=<%s,%s,%s,%s,%s>\n' "$match" "${#BASH_REMATCH[@]}" "${BASH_REMATCH[0]}" "${BASH_REMATCH[1]}" "${BASH_REMATCH[9]}" "${BASH_REMATCH[10]}" "${BASH_REMATCH[11]}"
