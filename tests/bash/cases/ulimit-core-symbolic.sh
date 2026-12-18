(
    ulimit -Sc hard
    printf 'hard-as-soft=%s\n' "$?"
    printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
)
(
    ulimit -c soft
    printf 'soft-as-both=%s\n' "$?"
    printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
)
printf 'outer: '
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
