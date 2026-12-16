show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a[9]=stale
mapfile a < lines
printf 'map=%s keys=<%s>\n' "$?" "${!a[*]}"
show "${a[@]}"
mapfile a < /dev/null
printf 'empty=%s\n' "$?"
show "${a[@]}"
