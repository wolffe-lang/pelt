a=(before)
i=2
a+=([i+=1]=$i)
declare -p a
printf 'i=%s\n' "$i"
