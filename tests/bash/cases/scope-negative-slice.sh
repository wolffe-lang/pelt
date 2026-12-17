a=(x y)
{
    printf '<%s>\n' "${a[@]:0:-1}"; printf 'same-line\n'
    printf 'later-line-inside\n'
}
printf 'after-construct status=%s\n' "$?"
f() {
    printf '<%s>\n' "${a[@]:0:-1}"
    printf 'later-line-in-function\n'
}
f; printf 'caller-same-line status=%s\n' "$?"
printf 'caller-next-line status=%s\n' "$?"
