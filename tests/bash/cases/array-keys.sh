show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a=([100]=big [10]='' [2]=small)
IFS=:
show "${!a[@]}"
show "${!a[*]}"
a=()
show "${!a[@]}"
unset a
a=scalar
show "${!a[@]}"
