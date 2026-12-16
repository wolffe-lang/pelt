show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a=('a b' '' 'f?')
show ${a[@]}
show ${a[*]}
show "${a[@]}"
a=('a:b' 'c d')
IFS=:
show ${a[@]}
show ${a[*]}
IFS=
show ${a[@]}
show ${a[*]}
