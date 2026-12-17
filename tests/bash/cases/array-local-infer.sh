show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
unset a
f() {
    local a=()
    declare -p a
    a+=(one 'two words')
    show "${a[@]}"
    local fetch=(python3 -I tools/fetch-toolchain.py)
    show "${fetch[@]}"
}
f
show "${a[@]}" "${fetch[@]}"
