# real time passes in a sleep; user time only where a loop runs, in the shell or in a child it waited for
busy='i=0; while [ $i -lt 100000 ]; do i=$((i+1)); done'
said() { case $2 in 0.00*) echo "$1 small" ;; *.*) echo "$1 large" ;; *) echo "$1 <$2>" ;; esac; }
TIMEFORMAT=%R; said "sleep real" "$( { time sleep 0.3; } 2>&1 )"
TIMEFORMAT=%U; said "sleep user" "$( { time sleep 0.3; } 2>&1 )"
TIMEFORMAT=%3U
eval "$busy"
{ time eval "$busy"; } 2>self
{ time :; } 2>after
{ time sh -c "$busy"; } 2>child
{ time : | sh -c "$busy"; } 2>stage
for w in self after child stage; do said "$w user" "$(cat $w)"; done
