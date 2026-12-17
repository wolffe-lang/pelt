declare -a a
declare -p a
a=()
declare -p a
a=([9]='' [2]='two words')
declare -p a
unset 'a[2]' 'a[9]'
declare -p a
a[7]=x
unset 'a[@]'
declare -p a
unset a
declare -p a
printf 'gone=%s\n' "$?"
