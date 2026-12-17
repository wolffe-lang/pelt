consume() {
    saved=$1
    case $saved in
        /dev/fd/*) printf 'path-kind=<fd>\n';;
        *) if [ -p "$saved" ]; then printf 'path-kind=<fifo>\n'; else printf 'path-kind=<other>\n'; fi;;
    esac
    if [ -r "$saved" ]; then printf 'active=<yes>\n'; else printf 'active=<no>\n'; fi
    cat "$saved"
}
consume <(printf 'lifetime-data\n')
child=$!
if [ -e "$saved" ]; then printf 'after-shell=<open>\n'; else printf 'after-shell=<closed>\n'; fi
PROBE_PATH=$saved /bin/sh -c '
    if [ -e "$PROBE_PATH" ]; then
        printf "after-child=<open>\n"
    else
        printf "after-child=<closed>\n"
    fi
'
[ -n "$child" ] && wait "$child" || exit 91
