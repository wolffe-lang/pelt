demo() { note='two words'; printf 'function=<%s:%s>\n' "$note" "$1"; }
demo=scalar
export demo
python3 -I -B ./export-f-env.py
bash --noprofile --norc -c 'type -t demo'
printf 'before=%s\n' "$?"
export -f demo
printf 'export=%s\n' "$?"
python3 -I -B ./export-f-env.py
bash --noprofile --norc -c 'demo arg; printf "child-scalar=<%s>\n" "$demo"'
printf 'after=%s\n' "$?"
