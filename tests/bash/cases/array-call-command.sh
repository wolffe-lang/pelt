a=(one two)
check() { printf 'argc=%s <%s>\n' "$#" "$*"; }
check "${a[@]}"
check ${a[@]+"${a[@]}"}
printf() { command echo "function=$1"; }
printf "${a[0]}"
command printf 'command=%s\n' "${a[1]}"
cmd=printf
"$cmd" "${a[1]}"
