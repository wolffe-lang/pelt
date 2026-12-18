producer() { printf 'one\ntwo\n'; return 23; }
producer | sed 's/^/  /'
rc=${PIPESTATUS[0]}
printf 'producer=<%s>\n' "$rc"
