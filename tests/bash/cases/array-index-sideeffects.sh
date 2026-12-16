i=1
a[i+=1]=two
a[3]=three
printf 'write=%s:%s\n' "$i" "${a[2]}"
v=${a[i+=1]}
printf 'read=%s:%s\n' "$i" "$v"
