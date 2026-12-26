demo() { printf 'valid\n'; }
export -f missing demo
printf 'mixed=%s\n' "$?"
bash --noprofile --norc -c demo
printf 'child=%s\n' "$?"
