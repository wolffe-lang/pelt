a=([8]=outer)
show() { printf '%s=<%s,%s>\n' "$1" "${!a[*]}" "${a[*]}"; }
change() { a+=(nested); }
f() { local -a a; show hidden; a[2]=local; local -a a; change; show inner; }
g() { declare -a a=([5]=private); show declared; return 7; }
f
show after
g
printf 'return=%s\n' "$?"
show final
