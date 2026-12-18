ulimit -c banana && printf 'unreachable\n'
printf 'guard=%s\n' "$?"
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
