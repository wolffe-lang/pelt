i=3
e=
a[i * 2 + 1]=seven
a[$((i-1))]=two
a[$e]=zero
printf '<%s,%s,%s,%s>\n' "${a[(i>1)?7:0]}" "${a[$(printf 2)]}" "${a[0 && (1/0)]}" "${a[${i} + 4]}"
