mkfifo release || exit 2
: <(IFS= read -r word < release; [ "$word" = go ] || exit 92; exit 19)
fore=$?
id=$!
printf 'ignored=<%s>\n' "$fore"
case $id in ''|*[!0-9]*) printf 'last-pid=<missing>\n';; *) printf 'last-pid=<set>\n';; esac
printf 'go\n' > release
wait "$id"
printf 'unused-wait=<%s>\n' "$?"
rm -f release
