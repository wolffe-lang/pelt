cat <(printf 'first\n') <(cat <(printf 'nested\n')) <(printf 'third\n')
status=$?
printf 'multiple-status=<%s>\n' "$status"
