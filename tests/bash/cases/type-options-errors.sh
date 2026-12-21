PATH=/nonexistent-pelt-type-search
type -t -- pelt_type_missing
printf 'missing=%s\n' "$?"
type -P printf
printf 'forced-miss=%s\n' "$?"
type -tp printf
printf 'path-last=%s\n' "$?"
type -pt printf
printf 'class-last=%s\n' "$?"
type -tP printf
printf 'forced-over-class=%s\n' "$?"
type -t --
printf 'empty=%s\n' "$?"
type -z printf
printf 'invalid=%s\n' "$?"
inside() { type -t outside; }
outside() { (inside); }
outside
unset -f outside
type -t outside
