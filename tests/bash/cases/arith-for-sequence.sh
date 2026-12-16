for (( i=0; i<3; i+=1 )); do
    if (( i == 1 )); then continue; fi
    printf 'item=<%s>\n' "$i"
done
status=$?
printf 'ended=<%s>\n' "$i"
printf 'loop-status=<%s>\n' "$status"
