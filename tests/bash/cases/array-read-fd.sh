show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

IFS=:
{
  read -r -u 3 -d '|' -a a
  printf 'first=%s\n' "$?"
  show "${a[@]}"
  read -r -d '|' -a a -u 3
  printf 'second=%s\n' "$?"
  show "${a[@]}"
} 3< fields
