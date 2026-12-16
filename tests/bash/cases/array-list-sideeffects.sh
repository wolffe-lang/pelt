a=seed
i=3
a=([i+=1]="$a" "$(printf ')')")
printf '<%s,%s,%s,%s>\n' "$i" "$a" "${a[4]}" "${a[5]}"
