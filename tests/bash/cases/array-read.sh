show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a[8]=old
extra=untouched
read -a a extra < words
printf 'read=%s extra=%s keys=<%s>\n' "$?" "$extra" "${!a[*]}"
show "${a[@]}"
read -r -a a < words
printf 'raw=%s\n' "$?"
show "${a[@]}"
