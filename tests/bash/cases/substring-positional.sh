set -- 'a b' '' c d
show() { printf 'fields=%s\n' "$#"; printf '<%s>\n' "$@"; }
show "${@:2:2}"
show "${@: -2}"
show "${@:0:2}"
