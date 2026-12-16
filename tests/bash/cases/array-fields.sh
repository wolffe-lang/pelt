show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a=([3]='a b' '' [9]=last)
show "${a[@]}"
show "pre${a[@]}post"
a=()
show "${a[@]}"
show "pre${a[@]}post"
a=('')
show "${a[@]}"
