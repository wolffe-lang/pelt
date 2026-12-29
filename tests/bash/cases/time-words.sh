# `time` is a keyword only as the first word of a pipeline
mkdir bin
printf '#!/bin/sh\necho "program $*"\n' >bin/time
chmod +x bin/time
PATH=$PWD/bin:$PATH
TIMEFORMAT=keyword
exec 2>&1
time :
\time a
'time' b
"ti"me c
w=time; $w d
x=1 time e
: | time f
command time g
echo time h
type -t time
time
time;
{ time -p >/dev/null; } 2>&1 | sed 's/[0-9]/9/g'
{ time -- :; } 2>&1 | sed 's/[0-9]/9/g'
time time :
time -q 2>/dev/null; echo "option $?"
for time in i; do echo "$time"; done
time=j; echo "$time"
