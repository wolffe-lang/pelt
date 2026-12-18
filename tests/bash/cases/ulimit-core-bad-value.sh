ulimit -c banana
printf 'bad=%s\n' "$?"
ulimit -Sc 999999999999999999999999999999999999
printf 'overflow=%s\n' "$?"
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
