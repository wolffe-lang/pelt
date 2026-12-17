a=(x y)
f() {
    printf '<%s>\n' "${a[]}"
    printf 'later-line-inside\n'
}
f; printf 'caller-same-line status=%s\n' "$?"
printf 'caller-next-line status=%s\n' "$?"
