show() { printf '<%s>' "$@"; printf '\n'; }
show "${nope[0]-e}" "${#nope[@]}" "${nope[@]}" "${nope[@]:1}"
a=(1 2); unset a
show "${a[0]-e}" "${#a[@]}" "${a[@]}" "${a[@]:0:1}"
b=(1 2 3); unset 'b[1]'
show "${b[1]-hole}" "${#b[@]}" "${b[@]}" "${!b[@]}"
set -u
show "${#nope[@]}" "${nope[@]+set}" "${b[@]}"
( show "${b[1]}" ) 2>/dev/null; show "status=$?"
( show "${nope[0]}" ) 2>/dev/null; show "status=$?"
