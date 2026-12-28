# A shell started with descriptor 0, 1 or 2 closed still starts programs, by
# every way it has, and the descriptor is closed in the program too (a child's
# own redirections are its own). The programs that look are not shells: a
# shell may open a missing descriptor for itself, as Bash 5.3 does with 2.
cat >../ways <<'END'
who=$1
saw() {
    case $3 in
    0) echo "$who $1: $2 open" >>../log ;;
    1) echo "$who $1: $2 closed" >>../log ;;
    *) echo "$who $1: $2 status $3" >>../log ;;
    esac
}
for n in 0 1 2; do
    env test -e /dev/fd/$n; saw simple $n $?
    (:; env test -e /dev/fd/$n); saw subshell $n $?
    x=$(env test -e /dev/fd/$n); saw substitution $n $?
    env test -e /dev/fd/$n & wait $!; saw background $n $?
    true | env test -e /dev/fd/$n; saw pipe-last $n $?
    env test -e /dev/fd/$n </dev/null >/dev/null 2>/dev/null; saw redirect $n $?
    (exec env test -e /dev/fd/$n); saw exec $n $?
done
# a first stage's status is not seen, so it says what it found into the pipe
ls -d /dev/fd/0 /dev/fd/1 /dev/fd/2 | sed "s/^/$who pipe-first: open /" >>../log
END
../sh ../ways no-0 <&- 2>/dev/null
../sh ../ways no-1 >&-
../sh ../ways no-2 2>&-
../sh ../ways none <&- >&- 2>&-
cat ../log
