show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
set -u
check() {
    show "${a[*]-plain}" "${a[*]:-colon}" "${a[*]:-}"
    show ${a[*]-plain} ${a[*]:-colon}
}
unset a
check
a=()
check
a=('')
check
a=([3]='x y' [6]=z)
unset IFS
check
IFS=:
check
IFS=
check
