ulimit -Sc 9
printf 'refusal=%s\n' "$?"
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
