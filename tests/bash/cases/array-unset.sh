a=(zero [4]=four)
unset 'a[0]'
printf 'zero=%s:<%s,%s>\n' "$?" "$a" "${!a[*]}"
unset -v 'a[8]'
printf 'missing=%s\n' "$?"
unset 'a[@]'
printf 'at=%s:%s\n' "$?" "${#a[@]}"
a[5]=five
unset 'a[*]'
printf 'star=%s:%s\n' "$?" "${#a[@]}"
a[6]=six
unset a
printf 'whole=%s:%s\n' "$?" "${#a[@]}"
a=scalar
printf 'scalar=<%s,%s>\n' "${!a[*]}" "$a"
