cat <(printf 'inner-data\n'; exit 7)
fore=$?
id=$!
printf 'front=<%s>\n' "$fore"
case $id in ''|*[!0-9]*) printf 'last-pid=<missing>\n';; *) printf 'last-pid=<set>\n';; esac
wait "$id"
printf 'waited=<%s>\n' "$?"
