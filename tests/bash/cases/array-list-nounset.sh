a=([5]=outer)
f() { local a=(before "${a[4]}" after); echo unreachable; }
( set -u; f )
printf 'status=%s\n' "$?"
declare -p a
