show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a=('a b' '' c)
IFS=:,
show "${a[*]}"
IFS=
show "${a[*]}"
unset IFS
show "${a[*]}"
a=()
show "${a[*]}"
