value='a  * b'
# od's column padding differs between systems: print only its byte values.
set -- $(od -An -v -tx1 <<< $value)
printf ' %s' "$@"; printf '\n'
set -- $(od -An -v -tx1 <<< '')
printf ' %s' "$@"; printf '\n'
set -- $(od -An -v -tx1 <<< 'row
')
printf ' %s' "$@"; printf '\n'
