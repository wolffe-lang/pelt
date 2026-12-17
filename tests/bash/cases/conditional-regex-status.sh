unset BASH_REMATCH
bad='['
[[ x =~ $bad ]]; invalid_first=$?; printf 'same-line=%s\n' "$invalid_first"
printf 'next-line first-slot=%s\n' "${BASH_REMATCH[0]+set}"
[[ the-fox =~ (fox) ]]; good=$?
[[ x =~ $bad ]]; invalid=$?; printf 'same-line=%s\n' "$invalid"
printf 'good=%s kept=<%s,%s>\n' "$good" "${BASH_REMATCH[0]-}" "${BASH_REMATCH[1]-}"
[[ x =~ fox ]]; miss=$?
printf 'miss=%s count=%s slot=%s\n' "$miss" "${#BASH_REMATCH[@]}" "${BASH_REMATCH[0]+set}"
