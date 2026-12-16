show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a=(outer)
f() {
  local -a a
  readarray -t a < lines
  printf 'alias=%s\n' "$?"
  show "${a[@]}"
}
f
show "${a[@]}"
mapfile -t a < lines
printf 'map=%s\n' "$?"
show "${a[@]}"
