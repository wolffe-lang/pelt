trap 'echo "trap $((i>0))"; exit 0' USR1
i=0
(sleep 1; kill -USR1 $$) &
while :; do i=$((i+1)); done
