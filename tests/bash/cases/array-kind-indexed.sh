a=seed
a[4]=four
printf 'before=<%s,%s,%s>\n' "$a" "${a[0]}" "${a[4]}"
a=after
printf 'after=<%s,%s,%s>\n' "$a" "${a[0]}" "${a[4]}"
