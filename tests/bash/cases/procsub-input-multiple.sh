# Older substitutions can already have been reaped when wait sees the PID.
# In that case accept only an observed disappearance, never merely EOF.
still_present() {
    if [ -d /proc/self ]; then [ -e "/proc/$1" ]; else ps -p "$1" -o pid= >/dev/null 2>&1; fi
}
join_older() {
    case $1 in ''|*[!0-9]*) return 1;; esac
    if wait "$1" 2>/dev/null; then return 0; fi
    remaining=64
    while still_present "$1"; do
        [ "$remaining" -gt 0 ] || return 1
        remaining=$((remaining - 1))
        /bin/sh -c ':'
    done
}
cat <(
    /bin/sh -c 'printf "%s\n" "$PPID"' > first.pid
    printf 'first\n'
) <(
    /bin/sh -c 'printf "%s\n" "$PPID"' > middle.pid
    cat <(printf 'nested\n')
    nested=$!
    [ -n "$nested" ] && wait "$nested" || exit 91
) <(printf 'third\n')
status=$?
last=$!
[ -n "$last" ] && wait "$last" || exit 91
IFS= read -r first < first.pid || exit 91
IFS= read -r middle < middle.pid || exit 91
join_older "$first" && join_older "$middle" || exit 91
rm -f first.pid middle.pid
printf 'multiple-status=<%s>\n' "$status"
