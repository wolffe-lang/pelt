show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
d=outer
f() {
    local d=$1 pre=()
    local net=() halt=()
    local rc=0 dv=() other
    pre+=("$d")
    net[3]=ether
    halt+=('')
    dv=(a b)
    show "$d" "${pre[@]}" "${!net[@]}" "${halt[@]}" "$rc" "${dv[@]}" "${other-none}"
}
f 'two words'
show "$d" "${net[@]}" "${pre[@]}" "${dv[@]}"
