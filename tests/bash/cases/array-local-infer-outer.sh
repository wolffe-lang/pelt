show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
change() { a[7]=child; }
f() {
    local a=("${a[@]}" local)
    show "${!a[@]}" "${a[@]}"
    change
    show "${a[@]}"
    return 7
}
a=before
f
printf 'rc=%s\n' "$?"
show "$a"
a=''
f
show "$a"
a=([2]=two [9]=nine)
f
show "${!a[@]}" "${a[@]}"
