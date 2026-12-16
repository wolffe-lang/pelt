unset RANDOM
printf 'after-unset=<%s>\n' "${RANDOM-unset}"
RANDOM=ordinary
printf 'after-assignment=<%s>\n' "$RANDOM"
