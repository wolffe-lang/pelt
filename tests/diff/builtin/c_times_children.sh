# line 2 is the time of the children waited for, in the background or not
busy='i=0; while [ $i -lt 200000 ]; do i=$((i+1)); done'
show() {
    times >times.out
    { read u s; read cu cs; } <times.out
    case $cu in 0m0.000*) echo "$1 zero" ;; *m*.*s) echo "$1 counted" ;; *) echo "$1 $cu" ;; esac
}
show before
sh -c "$busy"
show after
one=$cu
sh -c "$busy" &
wait "$!"
show waited
[ "$one" = "$cu" ] && echo "the second added nothing" || echo "the second added"
