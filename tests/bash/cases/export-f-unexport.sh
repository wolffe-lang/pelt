demo() { printf 'old\n'; }
export -f demo
bash --noprofile --norc -c demo
demo() { printf 'new\n'; }
bash --noprofile --norc -c demo
export -nf demo
printf 'unexport=%s\n' "$?"
python3 -I -B ./export-f-env.py
bash --noprofile --norc -c 'type -t demo'
printf 'child=%s\n' "$?"
demo
