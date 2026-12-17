show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
check() {
    ( show "${a[@]}" )
    printf 'at=%s\n' "$?"
    ( show "${a[*]}" )
    printf 'star=%s\n' "$?"
    show ${a[@]+"${a[@]}"} end
    show ${a[*]+"${a[*]}"} end
}
unset a
check
declare -a a
check
a=()
check
a=('')
check
