a=(x y)
readonly -a a
unset 'a[1]'
printf 'element=%s\n' "$?"
unset a
printf 'whole=%s\n' "$?"
( a=bad )
printf 'bare=%s\n' "$?"
declare -p a
