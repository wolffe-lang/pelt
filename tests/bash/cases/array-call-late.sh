a=(one two)
call() {
    echo "${a[@]}"
    command echo "${a[0]}"
    "$cmd" "${a[1]}"
}
cmd=echo
call
echo() { command printf 'fn=<%s>\n' "$*"; }
call
unset -f echo
call
