# What a program after `&` finds at 0, 1 and 2, and above: the null device,
# the shell's own two, and only what the shell or the command opened.
echo from-the-file >data
probe() { if [ "$2" = 0 ]; then echo "$1 open"; else echo "$1 closed"; fi; }
cat & wait $!; echo "plain: $?"
for n in 0 1 2 3; do env test -e /dev/fd/$n & wait $!; probe "plain $n" $?; done
cat <data & wait $!; echo "own input: $?"
cat <&- <data & wait $!; echo "closed, then own input: $?"
env test -e /dev/fd/0 <&- & wait $!; probe "0 closed by the command: 0" $?
env test -e /dev/fd/1 >&- & wait $!; probe "1 closed by the command: 1" $?
env test -e /dev/fd/3 3<&0 & wait $!; probe "3 from 0: 3" $?
env sh -c 'echo to-error >&2' 2>&1 & wait $!; echo "2 to 1: $?"
env echo kept >out & wait $!; echo "own output: $(cat out)"
exec 3<data
cat <&3 & wait $!; echo "from an open 3: $?"
exec 3<data
env sh -c 'read x <&3; echo "3 handed on: $x"' & wait $!
exec 3<&-
env test -e /dev/fd/3 & wait $!; probe "3 closed again: 3" $?
( cat & wait $!; echo "in a subshell: $?" )
echo piped | { cat & wait $!; echo "beside a pipe: $?"; }
{ cat & wait $!; echo "in a braced list with its own input: $?"; } <data
