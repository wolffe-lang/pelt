show() { printf '<%s>' "$@"; printf '\n'; }
a=(a0 a1 a2)
v=${a[u]} w=${#a[u]}; show "$v" "$w"
show "${a[u]}" "${#a[u]}"
v=${nope[1]} w=${#nope[@]} x=${nope[1]-none}; show "$v" "$w" "$x"
show "${nope[1]}" "${#nope[@]}" "${nope[@]}" "${nope[@]:1}"
s=str; v=${s[0]} w=${s[1]-none} n=${#s[@]}; show "$v" "$w" "$n"
show "${s[0]}" "${s[1]-none}" "${#s[@]}" "${s[@]}"
unset a; v=${a[1]-gone} n=${#a[@]}; show "$v" "$n"
b=(b0 b1 b2); unset 'b[1]'; v=${b[1]-hole} n=${#b[@]} w=${b[2]}; show "$v" "$n" "$w"
show "${b[1]-hole}" "${!b[@]}" "${b[@]:1:1}"
c=(c0 c1)
f() { local c=scalar; v=${c[1]-none} n=${#c[@]}; show "$v" "$n" "${c[1]-none}" "${#c[@]}"; }
f; v=${c[1]} n=${#c[@]}; show "$v" "$n"
k=2; unset k; v=${a[k]-none} w=${b[k]}; show "$v" "$w"
