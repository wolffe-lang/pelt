a=(one two)
printf() { command printf 'f:%s\n' "$1"; }
echo() { command echo "f:$1"; }
printf "${a[0]}"
command printf 'c:%s\n' "${a[1]}"
echo "${a[1]}"
command echo "c:${a[0]}"
