# Bash requires expand_aliases in a noninteractive script; pelt already
# recognizes aliases there. Set up the same lookup state for each shell.
if command -v shopt >/dev/null 2>&1; then shopt -s expand_aliases; fi
/bin/mkdir first second
for name in ali if fn printf external; do
    : > "first/$name"
    /bin/chmod +x "first/$name"
done
: > second/external
/bin/chmod +x second/external
PATH=first:second
alias ali=':'
fn() { :; }
type -t ali if fn printf external missing
printf 'class-status=%s\n' "$?"
type -p ali if fn printf external missing
printf 'optional-path-status=%s\n' "$?"
type -p ali if fn printf
printf 'no-output-status=%s\n' "$?"
type -P ali if fn printf external missing
printf 'forced-path-status=%s\n' "$?"
type -P first/external first/missing
printf 'literal-path-status=%s\n' "$?"
unset -f fn
unalias ali
type -t fn ali
