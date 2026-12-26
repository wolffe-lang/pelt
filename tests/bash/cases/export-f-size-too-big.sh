python3 -I -B ./export-f-size.py too-big || exit 90
. ./large-function.sh || exit 91
export -f demo
printf 'export=%s\n' "$?"
bash --noprofile --norc -c demo
printf 'child=%s\n' "$?"
unset -f demo
bash --noprofile --norc -c 'printf "after-unset\n"'
