# the figures go to the shell's own standard error, whatever the command redirects
TIMEFORMAT=figures
{ time echo out 2>cmd.err; } 2>shell.err
echo "command <$(cat cmd.err)> shell <$(cat shell.err)>"
{ time { echo out; echo err >&2; } >group.out 2>&1; } 2>shell.err
echo "group <$(cat group.out)> shell <$(cat shell.err)>"
{ time echo a | cat; } 2>shell.err
echo "pipeline <$(cat shell.err)>"
v=$( { time echo in; } 2>&1 ); echo "substitution <$v>"
{ time : & wait; } 2>shell.err
echo "background <$(cat shell.err)>"
{ time { time :; }; } 2>shell.err
echo "nested <$(cat shell.err)>"
