code() { return "$1"; }
code 8 | true
printf 'outer-before=<%s> substitution={%s}\n' "${PIPESTATUS[*]}" "$(code 11 | code 12; printf 'inner=<%s> status=%s' "${PIPESTATUS[*]}" "$?")"
(
    code 13 | code 14
    printf 'subshell-inner=<%s> status=%s\n' "${PIPESTATUS[*]}" "$?"
    exit 6
)
printf 'outer-after=<%s> status=%s\n' "${PIPESTATUS[*]}" "$?"
