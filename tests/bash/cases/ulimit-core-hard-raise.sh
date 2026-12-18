ulimit -Hc 6
printf 'lower=%s\n' "$?"
ulimit -Hc 8
printf 'raise=%s\n' "$?"
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
