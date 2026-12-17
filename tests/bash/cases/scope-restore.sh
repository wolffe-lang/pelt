a=(x y)
v=outer
f() {
    local v=inner
    printf 'in-function v=%s\n' "$v"
    printf '<%s>\n' "${a[]}"
    printf 'later-line-in-function\n'
}
f; printf 'caller-same-line\n'
printf 'after-call v=%s status=%s\n' "$v" "$?"
{ printf 'to-file\n'; printf '<%s>\n' "${a[]}"; printf 'same-group\n'; } >out 2>err
printf 'after-redirect status=%s\n' "$?"
n=0; while IFS= read -r l; do n=$((n+1)); done <out; printf 'out-lines=%s\n' "$n"
n=0; while IFS= read -r l; do n=$((n+1)); done <err; printf 'err-lines=%s\n' "$n"
printf '<%s>\n' "${a[]}" >out2; printf 'same-line\n'
printf 'stdout-restored\n'
n=0; while IFS= read -r l; do n=$((n+1)); done <out2; printf 'out2-lines=%s\n' "$n"
