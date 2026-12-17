mkfifo release || exit 2
head -n 1 <(
    printf 'first-line\n'
    IFS= read -r word < release
    [ "$word" = go ] || exit 92
    printf 'past-reader\n'
    printf 'still running\n' > survived
)
fore=$?
id=$!
printf 'go\n' > release
wait "$id"
status=$?
printf 'head-status=<%s>\nsigpipe-wait=<%s>\n' "$fore" "$status"
if [ -e survived ]; then printf 'survived=<yes>\n'; else printf 'survived=<no>\n'; fi
rm -f release survived
