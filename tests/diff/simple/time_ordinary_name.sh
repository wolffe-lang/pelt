# `time` is not a reserved word: a function may have the name
time() { echo "function $*"; }
time a b
time -p c | sed 's/^/piped /'
! time d; echo $?
command -v time
time=5; echo "$time"
