show() { printf '<%s>' "$@"; printf '\n'; }
a=(a0 a1 a2); k=2
set -u
v=${a[k]} w=${#a[k]} n=${#a[@]}; show "$v" "$w" "$n"
show "${a[1]}" "${a[@]:k}" "${!a[@]}" "${a[k]}"
v=${a[5]-dflt} w=${nope[1]-none}; show "$v" "$w"
( v=${a[5]}; show "unreached $v" ) 2>/dev/null; show "status=$?"
( show "${a[5]}" ) 2>/dev/null; show "status=$?"
( v=${a[u]}; show "unreached $v" ) 2>/dev/null; show "status=$?"
( show "${a[u]}" ) 2>/dev/null; show "status=$?"
( v=${nope[1]}; show "unreached $v" ) 2>/dev/null; show "status=$?"
( v=${a[$u]}; show "unreached $v" ) 2>/dev/null; show "status=$?"
k=1; v=${a[k]}; show "$v"
