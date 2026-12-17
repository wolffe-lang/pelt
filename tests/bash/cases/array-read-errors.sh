readonly -a a=(keep)
read -a a < words
printf 'readonly=%s:<%s>\n' "$?" "${a[*]}"
read -a 9bad < words
printf 'invalid=%s\n' "$?"
