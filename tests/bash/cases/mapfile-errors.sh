readonly -a a=(keep)
mapfile a < lines
printf 'readonly=%s:<%s>\n' "$?" "${a[*]}"
readarray 9bad < lines
printf 'invalid=%s\n' "$?"
