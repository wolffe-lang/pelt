( ulimit -c 0 && exec python3 -I -B ./core-limit-child.py )
printf 'child=%s\n' "$?"
printf 'soft=%s hard=%s\n' "$(ulimit -Sc)" "$(ulimit -Hc)"
