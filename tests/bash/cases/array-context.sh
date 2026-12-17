a=([5]=outer)
b=scalar
f() { a[6]=global; local -a b=(one two); printf 'inner=<%s>\n' "${b[*]}"; }
g() { local a=scalar; printf 'shadow=<%s,%s>\n' "${!a[*]}" "${a[*]}"; }
f
g
( unset 'a[5]'; a[9]=sub; printf 'sub=<%s>\n' "${a[*]}" )
x=$(a[5]=capture; printf '%s' "${a[*]}")
printf 'back=<%s,%s,%s,%s>\n' "$x" "${!a[*]}" "${a[*]}" "$b"
