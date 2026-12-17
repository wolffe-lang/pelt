a=(x 'y z' w)
show() { printf '<%s>' "$@"; printf '\n'; }
show "${a[@]}" "${a[1]}" "${#a[@]}"
show "${a[1]}${a[@]}"
show "${#a[1]}" "${!a[@]}" "${a[@]:1:1}"
for i in 0 1 2; do show "${a[i]}" "${a[@]}"; done
set -u
show "${a[2]}" "${a[*]}" "${#a[@]}"
