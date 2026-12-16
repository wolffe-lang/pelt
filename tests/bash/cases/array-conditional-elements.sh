a[3]=7
a[4]=8
a[5]='two words *'
i=3
[[ ${a[i++]} -eq 7 ]]
printf 'number=%s:%s\n' "$?" "$i"
[[ ${a[--i]} == 7 ]]
printf 'string=%s:%s\n' "$?" "$i"
[[ ${a[i+=1,i]} == 8 ]]
printf 'comma=%s:%s\n' "$?" "$i"
[[ ${a[i+1]} == 'two words *' ]]
printf 'space=%s:%s\n' "$?" "$i"
[[ yes == yes || ${a[i++]} == no ]]
printf 'skip=%s:%s\n' "$?" "$i"
