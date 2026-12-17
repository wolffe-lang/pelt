a=(p q r)
show() { printf '<%s>' "$@"; printf '\n'; }
show "${a[1]}" "${x:=1}"; show "x=$x"
show "${a[@]}" "$((y=2))"; show "y=$y"
show "${#a[@]}" "${z:-unset}"; show "z=${z-gone}"
i=0; show "${a[i]}" "$((i+=1))" "${a[i]}"; show "i=$i"
