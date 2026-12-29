# what may follow `time`, and what may not
TIMEFORMAT=t
try() { printf '%s: ' "$1"; ( eval "$1" ) 2>out; st=$?; if [ $st = 2 ]; then echo error; else echo "$(tr '\n' ' ' <out)$st"; fi; }
try '( time )'
try '{ time; }'
try 'time &
wait'
try 'time && :'
try 'time | :'
try 'time() { :; }'
try '! time ! :'
try 'time if false; then :; fi'
try 'time for i in 1 2; do :; done'
try 'time [[ a = b ]]'
try 'time (( 0 ))'
try 'time \
:'
try 'time # words'
try 'time
false'
