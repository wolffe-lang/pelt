demo() { printf 'subshell-only\n'; }
(export -f demo; bash --noprofile --norc -c demo)
python3 -I -B ./export-f-env.py
bash --noprofile --norc -c 'type -t demo'
printf 'parent-child=%s\n' "$?"
