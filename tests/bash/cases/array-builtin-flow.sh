a=(7 1)
f() { return "${a[0]}"; echo unreachable; }
g() { return "${a[i++]}"; echo unreachable; }
i=0
f
printf 'first=%s\n' "$?"
g
printf 'next=%s i=%s\n' "$?" "$i"
for n in 1 2; do echo "first=$n"; break "${a[1]}"; echo unreachable; done
for n in 1 2; do echo "next=$n"; break "${a[i++]}"; echo unreachable; done
printf 'i=%s\n' "$i"
