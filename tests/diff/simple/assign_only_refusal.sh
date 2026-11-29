(trap 'echo "y $y"' EXIT; y=1; x=$(( (y+=1) + 1/0 )); echo not reached) 2>/dev/null || echo refused
(trap 'echo "z $z"' EXIT; z=1; readonly w=0; w=$((z+=1))) 2>/dev/null || echo "refused readonly"
