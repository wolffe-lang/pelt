a=(one two)
alias speak='echo alias'
alias direct='command echo direct'
speak "${a[@]}"
echo() { command printf 'fn=<%s>\n' "$*"; }
speak "${a[@]}"
direct "${a[1]}"
