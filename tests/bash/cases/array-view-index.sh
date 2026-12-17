show() { printf '<%s>' "$@"; printf '\n'; }
a=(a0 a1 a2 a3 a4)
i=1; j=2
show "${a[i+1]}" "${a[j*2]}" "${a[$j]}" "${a[${#a[@]}-1]}"
show "${a[$(echo 3)]}"
n=0; show "${a[n++]}" "${a[n++]}"; show "n=$n"
m=0; show "${a[m=4]}"; show "m=$m"
k=0; for t in 1 2 3; do show "${a[k++]}"; done; show "k=$k"
