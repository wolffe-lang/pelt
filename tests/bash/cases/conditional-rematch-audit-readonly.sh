[[ old =~ (old) ]]
readonly BASH_REMATCH
[[ new =~ (new) ]]; yes=$?
printf 'yes=%s then=<%s>\n' "$yes" "${BASH_REMATCH[1]-}"
[[ new =~ old ]]; no=$?
printf 'no=%s then=<%s>\n' "$no" "${BASH_REMATCH[1]-}"
