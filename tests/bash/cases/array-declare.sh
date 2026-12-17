show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

declare -a a
printf 'declare=%s\n' "$?"
show "${a[@]}"
b=before
declare -a b
b[3]=three
show "${b[@]}"
declare -a c=('a b' [4]=last)
show "${c[@]}"
show "${!c[@]}"
