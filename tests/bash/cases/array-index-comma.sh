i=2
a[(i+=1,i*2)]=six
printf 'write=%s:<%s>\n' "$i" "${a[6]}"
v=${a[i*=2,i]}
printf 'read=%s:<%s>\n' "$i" "$v"
