ulimit -Hc
ulimit -Sc unlimited
printf 'set=%s\n' "$?"
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
