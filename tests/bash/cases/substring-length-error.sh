value=abc
(printf 'unexpected=<%s>\n' "${value:2:-3}")
printf 'slice-status=<%s>\n' "$?"
