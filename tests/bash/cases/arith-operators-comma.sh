i=0
printf 'comma=<%s> after=<%s>\n' "$((i = 2, i += 3, i * 2))" "$i"
printf 'skip=<%s,%s> after=<%s>\n' "$((0 && i++))" "$((1 || ++i))" "$i"
