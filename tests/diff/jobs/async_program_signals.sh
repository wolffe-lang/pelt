# The signals a program after `&` starts with: INT and QUIT ignored, what the
# shell ignores ignored, and everything else, a caught signal too, at its
# default.
says() { if [ "$2" -gt 128 ]; then echo "$1 ended it"; else echo "$1: $2"; fi; }
try() { env sh -c "kill -$1 \$\$; echo '$1 ignored'" & wait $!; says $1 $?; }
{
for s in INT QUIT HUP TERM PIPE USR1; do try $s; done
trap 'echo caught' USR1; try USR1
trap '' HUP; try HUP
trap '' PIPE; try PIPE
trap - HUP PIPE; try HUP; try PIPE
( try INT; try TERM )
nohup env sh -c 'kill -HUP $$; echo "HUP ignored under nohup"' & wait $!; says nohup $?
} 2>/dev/null
