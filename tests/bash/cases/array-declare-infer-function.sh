show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
change() { a+=(nested); }
f() { declare a=([4]=private); change; show "${!a[@]}" "${a[@]}"; }
g() { declare a=(); show "${a[@]}"; return 3; }
a=scalar
f
show "$a"
a=([8]=outer)
g
printf 'rc=%s\n' "$?"
f
declare -p a
