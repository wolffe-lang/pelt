(
    ulimit -c 0
    printf 'set=<%s>\n' "$?"
    printf 'soft=<%s> hard=<%s>\n' "$(ulimit -c)" "$(ulimit -Hc)"
)
