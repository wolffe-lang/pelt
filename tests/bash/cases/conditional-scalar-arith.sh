n=14
[[ n+1 -eq 16#f ]]; yes=$?
[[ n -gt 2#1111 ]]; no=$?
[[ 'n + 1' -eq 15 ]]; quoted=$?
printf 'numeric=<%s> false=<%s> quoted=<%s>\n' "$yes" "$no" "$quoted"
