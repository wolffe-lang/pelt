show() { printf '<%s>' "$@"; printf '\n'; }
count() { n=0; while IFS= read -r l; do n=$((n+1)); done <err; show "lines=$n"; }
a=(x y z)
RANDOM=7; r1=$RANDOM; r2=$RANDOM
RANDOM=7; set -- "${a[1]}" "$RANDOM" "${a[@]}" "$RANDOM"; [ "$2" = "$r1" ] && [ "$6" = "$r2" ] && show once-each
RANDOM=7; set -- "${a[RANDOM%3]}"; v=$RANDOM; [ "$v" = "$r2" ] && show index-once
SECONDS=100; set -- "${a[0]}" "$SECONDS" "${#a[@]}"; [ "$2" -ge 100 ] && [ "$2" -le 102 ] && show "$1" "$3" secs
show "${a[1]}" "$((SECONDS=50))" "${a[2]}"; [ "$SECONDS" -ge 50 ] && [ "$SECONDS" -le 51 ] && show secs-once
false; show "${a[2]}" "$?" "${a[@]}" "$?"
{ show "${a[1]}" "${a[]}"; } 2>err; count
( show "${a[0]}" "${nope?gone}" ) 2>err; count
show "${#a[@]}" "${a[@]: -1}"
