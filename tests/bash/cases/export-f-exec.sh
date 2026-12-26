demo() { printf 'exec=<%s>\n' "$1"; }
export -f -- demo
exec bash --noprofile --norc -c 'demo replaced'
