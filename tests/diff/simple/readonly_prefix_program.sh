r=1
export r
readonly r
(r=2 cat </dev/null; echo "ran cat $?") || echo "refused cat"
(r=2 /bin/echo hi; echo "ran echo $?") || echo "refused echo"
(r=2 PATH=/bin:/usr/bin cat </dev/null; echo "ran path $?") || echo "refused path"
(r=1 cat </dev/null; echo "ran same $?") || echo "refused same"
(r=2 sh -c 'echo "child $r"' </dev/null; echo "ran child $?") || echo "refused child"
(r=2 nosuchcmd_x; echo "ran missing $?") || echo "refused missing"
(r=2 sh -c 'echo ran > ran' </dev/null) || echo "refused side"
[ -e ran ] || echo "did not run"
