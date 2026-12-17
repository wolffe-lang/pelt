[[ top =~ (top) ]]
match_in_function() { [[ fun =~ (fun) ]]; }
match_in_function
printf 'after-func=<%s>\n' "${BASH_REMATCH[1]}"
( [[ sub =~ (sub) ]]; printf 'child=<%s>\n' "${BASH_REMATCH[1]}" )
printf 'after-sub=<%s>\n' "${BASH_REMATCH[1]}"
arg=$( [[ cmd =~ (cmd) ]]; printf '%s' "${BASH_REMATCH[1]}" )
printf 'command=<%s> after-cmd=<%s>\n' "$arg" "${BASH_REMATCH[1]}"
