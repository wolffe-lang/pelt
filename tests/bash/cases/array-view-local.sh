a=(outer1 outer2)
show() { printf '<%s>' "$@"; printf '\n'; }
f() { local a=(in1 in2 in3); show "${a[@]}" "${#a[@]}" "${a[2]}"; }
g() { local a=scalar; show "${a[@]}" "${#a[@]}" "${a[0]}" "${a[1]-none}"; }
f; show "${a[@]}" "${#a[@]}"
g; show "${a[@]}" "${a[1]}"
for k in 1 2; do f; g; done
show "${a[@]}"
