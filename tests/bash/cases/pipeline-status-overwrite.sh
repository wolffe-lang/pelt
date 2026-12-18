code() { return "$1"; }
code 5 | code 12 | true
printf 'quoted=<%s><%s><%s>\n' "${PIPESTATUS[@]}"
printf 'after-printf=<%s> count=%s\n' "${PIPESTATUS[*]}" "${#PIPESTATUS[@]}"
code 9 | true
saved="${PIPESTATUS[*]}" first="${PIPESTATUS[0]}"
printf 'captured=<%s> first=<%s> after-assignment=<%s>\n' "$saved" "$first" "${PIPESTATUS[*]}"
