# line 1 is the shell's own time: a busy loop shows in it, and not in line 2
i=0; while [ $i -lt 300000 ]; do i=$((i+1)); done
times >times.out
{ read u s; read cu cs; } <times.out
case $u in 0m0.000*) echo "own zero" ;; *m*.*s) echo "own counted" ;; *) echo "own $u" ;; esac
case $cu in 0m0.000*) echo "children zero" ;; *) echo "children $cu" ;; esac
