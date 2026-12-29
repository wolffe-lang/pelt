# The variables a program after `&` is given: the exported ones that are
# set, and the command's own, which the shell does not keep.
export A=1; P=plain
show='echo "$1: A=${A-unset} B=${B-unset} P=${P-unset}"'
env sh -c "$show" sh plain & wait $!
A=2 B=3 env sh -c "$show" sh own & wait $!
env sh -c "$show" sh after & wait $!
A=changed
env sh -c "$show" sh changed & wait $!
( A=inner; export P; env sh -c "$show" sh subshell & wait $! )
A=4 env sh -c "$show" sh first | cat & wait $!
echo x | B=5 env sh -c "$show" sh last & wait $!
unset A; export P
env sh -c "$show" sh unset & wait $!
echo "the shell: A=${A-unset} B=${B-unset} P=$P"
