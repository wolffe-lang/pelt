i=5
printf 'inc=<%s,%s,%s>\n' "$((i++))" "$((++i))" "$i"
printf 'dec=<%s,%s,%s>\n' "$((i--))" "$((--i))" "$i"
