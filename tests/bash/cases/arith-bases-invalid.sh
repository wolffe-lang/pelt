(printf 'unexpected=<%s>\n' "$((2#2))")
printf 'invalid-digit=<%s>\n' "$?"
(printf 'unexpected=<%s>\n' "$((65#1))")
printf 'invalid-base=<%s>\n' "$?"
