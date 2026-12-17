show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
a=([8]=global)
f() {
    local a=("$1")
    if [ "$1" = outer ]; then f inner; fi
    show "${a[@]}"
}
g() {
    declare a=(sub)
    ( a+=(more); show "${a[@]}" )
    result=$(a+=(captured); show "${a[@]}")
    show "$result" "${a[@]}"
}
f outer
g
show "${!a[@]}" "${a[@]}"
