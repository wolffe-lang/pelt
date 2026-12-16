n=0
for (( ; ; )); do
    printf 'empty-test=<%s>\n' "$n"
    (( n += 1 ))
    if (( n == 2 )); then break; fi
done
printf 'empty-end=<%s>\n' "$n"
for (( n=2; n<2; n+=1 )); do
    printf 'unexpected\n'
done
printf 'never-status=<%s>\n' "$?"
