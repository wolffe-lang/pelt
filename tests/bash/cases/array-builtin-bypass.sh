a=(one two)
printf() { command printf 'f:%s\n' "$1"; }
builtin printf 'b:%s\n' "${a[0]}"
