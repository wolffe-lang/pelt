show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

set -u
a=()
show "${a[@]}"
show "${a[*]}"
printf 'empty=%s\n' "${#a[@]}"
unset a
show "${a[@]}"
show "${a[*]}"
( printf '%s\n' "${#a[@]}" )
printf 'absent=%s\n' "$?"
a[3]=three
( printf '%s\n' "$a" )
printf 'zero=%s\n' "$?"
