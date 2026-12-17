show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
unset a
declare a=(one 'two words')
show "${a[@]}"
a=([9]=old)
declare a=([4]=new next)
declare -p a
unset a
a=scalar
declare a=()
declare -p a
show "${a[@]}"
