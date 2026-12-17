show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
( local outside=(bad) )
printf 'outside=%s\n' "$?"
f() { local a=(first); local a=(again); show "${a[@]}"; }
f
readonly -a a=(locked)
g() { local a=(bad); }
( g )
printf 'readonly=%s\n' "$?"
show "${a[@]}"
