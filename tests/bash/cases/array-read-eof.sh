show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a[7]=old
read -a a < partial
printf 'partial=%s\n' "$?"
show "${a[@]}"
read -a a < /dev/null
printf 'eof=%s\n' "$?"
show "${a[@]}"
