a=(one two)
printf 'printf=%s\n' "${a[0]}"
echo "echo=${a[1]}"
i=0
printf 'again=%s\n' "${a[i++]}"
echo "again=${a[i++]}"
printf 'i=%s\n' "$i"
