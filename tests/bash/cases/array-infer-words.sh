show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
text='(x y)'
v='one two'
f() {
    local left=("$v" '' f? [7]=$v) right=(')' "$text") plain="$text"
    show "${!left[@]}" "${left[@]}"
    show "${right[@]}" "$plain"
}
f
