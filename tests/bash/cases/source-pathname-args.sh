source ./part.sh 'two words' ''
printf 'return=<%s> visible=<%s> parent=<%s,%s>\n' "$?" "$from_source" "$#" "$1"
