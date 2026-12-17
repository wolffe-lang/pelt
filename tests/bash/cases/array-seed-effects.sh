show() { printf '<%s>' "$@"; printf '\n'; }
a=(a0 a1 a2 a3 a4 a5 a6 a7 a8)
i=1; v=${a[i++]}; show "$v" "i=$i"
v=${a[i++]} w=${a[i]}; show "$v" "$w" "i=$i"
show "${a[i++]}" "${a[i]}" "i=$i"
j=1; v=${a[j+=2]}; show "$v" "j=$j"
show "${a[j=5]}" "j=$j"
v=${a[$((j-1))]} w=${a[$(echo 2)]}; show "$v" "$w"
show "${a[$(echo 6)]}" "${a[`echo 7`]}"
unset x; v=${a[${x:=3}]}; show "$v" "x=$x"
k=1; k=4 v=${a[k]}; show "$v" "k=$k"
k=2 v=${a[k]} k=6 w=${a[k]}; show "$v" "$w" "k=$k"
RANDOM=3; r1=$RANDOM; r2=$RANDOM
RANDOM=3; v=${a[RANDOM%9]}; n=$RANDOM; [ "$v" = "${a[r1%9]}" ] && [ "$n" = "$r2" ] && show random-once
SECONDS=4; v=${a[SECONDS]}; case $v in a4|a5) show seconds ;; *) show "seconds $v" ;; esac
l=$LINENO; b[l+1]=next
v=${b[LINENO]}; show "$v" "${b[LINENO-1]}"
z=010; h=0x3; m=-1
v=${a[z]} w=${a[h]} x=${a[m]}; show "$v" "$w" "$x"
show "${a[z]}" "${a[h]}" "${a[m]}" "${#a[z]}"
