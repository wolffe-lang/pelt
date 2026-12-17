[[ zzabxx =~ a. ]]; yes=$?
[[ zzabxx =~ ac ]]; no=$?
printf 'yes=%s no=%s\n' "$yes" "$no"
