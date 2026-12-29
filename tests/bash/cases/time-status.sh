TIMEFORMAT=t
f() { return 4; }
exec 2>&1
time :; echo "ok $?"
time false; echo "false $?"
time f; echo "function $?"
time ! :; echo "not $?"
! time :; echo "not before $?"
! time false; echo "not before false $?"
time : | f; echo "pipeline $? ${PIPESTATUS[@]}"
time f | :; echo "first $? ${PIPESTATUS[@]}"
set -o pipefail; time f | :; echo "pipefail $?"; set +o pipefail
time false && echo no || echo yes
if time :; then echo then; fi
time { :; f; }; echo "group $?"
time (exit 6); echo "subshell $?"
time x=1; echo "assignment $? $x"
( time exit 7; echo not reached ); echo "exit $?"
( set -e; time false; echo not reached ); echo "errexit $?"
g() { time return 8; echo not reached; }; g; echo "return $?"
for i in 1 2; do time break; done; echo "break $? $i"
