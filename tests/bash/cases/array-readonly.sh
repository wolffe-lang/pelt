readonly -a a=(one [3]=three)
declare -ar b=([4]=four)
declare -p a b
( a[1]=bad )
printf 'set=%s\n' "$?"
( a[3]+=bad )
printf 'append=%s\n' "$?"
( a=(bad) )
printf 'replace=%s\n' "$?"
( b+=(bad) )
printf 'extend=%s\n' "$?"
printf 'back=<%s,%s>\n' "${a[*]}" "${b[*]}"
