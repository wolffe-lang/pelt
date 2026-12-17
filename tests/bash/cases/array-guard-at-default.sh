show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
check() {
    show "${a[@]-plain}" "${a[@]:-colon}"
    show ${a[@]-plain} ${a[@]:-colon}
}
unset a
check
a=()
check
a=('')
check
a=([5]='x y' '' z)
check
