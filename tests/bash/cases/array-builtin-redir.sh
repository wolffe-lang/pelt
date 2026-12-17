a=(word dest other)
printf 'plain\n' > "${a[0]}"
read -r first < word
printf '%s\n' "${a[1]}" > "${a[2]}"
read -r second < other
i=0
printf '%s\n' "${a[i++]}" > "${a[i++]}"
read -r third < dest
printf '<%s,%s,%s> i=%s\n' "$first" "$second" "$third" "$i"
