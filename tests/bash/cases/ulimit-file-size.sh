(
    ulimit -Sf 128
    printf 'set=<%s>\n' "$?"
    printf 'soft=<%s> default=<%s>\n' "$(ulimit -Sf)" "$(ulimit)"
)
