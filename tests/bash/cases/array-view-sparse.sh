show() { printf '<%s>' "$@"; printf '\n'; }
a=([0]=zero [5]=five [1000]=thousand [1000000]=million)
show "${a[5]}" "${a[1000]}" "${a[1000000]}" "${a[4]-hole}"
show "${#a[@]}" "${!a[@]}"
show "${a[@]:1:2}" "|" "${a[@]:6}" "|" "${a[@]:1000:5}" "|" "${a[@]:2000000}"
for i in 0 5 6 1000; do show "$i=${a[i]-hole}"; done
set -u
show "${a[1000000]}" "${#a[@]}"
