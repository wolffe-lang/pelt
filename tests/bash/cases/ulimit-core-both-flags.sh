ulimit -HSc
ulimit -HSc 6
printf 'set=%s\n' "$?"
ulimit -HSc
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
