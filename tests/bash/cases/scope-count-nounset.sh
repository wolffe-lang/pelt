set -u
printf 'start\n'
printf '<%s>\n' "${#nope[@]}"; printf 'same-line\n'
printf 'next-line status=%s\n' "$?"
{
    printf '<%s>\n' "${#nope[*]}"
    printf 'later-line-inside\n'
}
printf 'after-construct status=%s\n' "$?"
f() {
    printf '<%s>\n' "${#nope[@]}"
    printf 'later-line-in-function\n'
}
f; printf 'caller-same-line status=%s\n' "$?"
printf 'end\n'
