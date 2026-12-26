demo() { printf 'old\n'; }
export -f demo
unset -f demo
demo() { printf 'new\n'; }
python3 -I -B ./export-f-env.py
bash --noprofile --norc -c 'type -t demo'
printf 'child=%s\n' "$?"
demo
