unset SECONDS
printf 'after-unset=<%s>\n' "${SECONDS-unset}"
SECONDS=ordinary
printf 'after-assignment=<%s>\n' "$SECONDS"
