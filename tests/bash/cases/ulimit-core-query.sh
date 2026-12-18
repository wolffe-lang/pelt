command -v ulimit
ulimit -c
ulimit -Sc
ulimit -Hc
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
