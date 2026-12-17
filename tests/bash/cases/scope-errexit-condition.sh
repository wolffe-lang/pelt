a=(x y)
f() {
    set -e
    printf '<%s>\n' "${a[]}"
    printf 'later-line-in-function\n'
}
if f; then printf 'if-true\n'; else printf 'if-false status=%s\n' "$?"; fi
printf 'after-if status=%s\n' "$?"
case $- in *e*) printf 'errexit on\n' ;; *) printf 'errexit off\n' ;; esac
f || printf 'or-branch status=%s\n' "$?"
printf 'end status=%s\n' "$?"
