# the format is read when the command has ended
exec 2>&1
TIMEFORMAT=before
time TIMEFORMAT=after
time TIMEFORMAT=once true
time :
f() { local TIMEFORMAT=inner; time :; }
f
time :
( TIMEFORMAT=sub; time : )
time unset TIMEFORMAT | :
