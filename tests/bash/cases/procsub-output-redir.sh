mkfifo ack || exit 2
printf 'to reader\n' > >(IFS= read -r line; printf '%s\n' "$line" > ack)
fore=$?
id=$!
IFS= read -r answer < ack
wait "$id"
status=$?
printf 'redirect-status=<%s>\nredirected=<%s>\nwait=<%s>\n' "$fore" "$answer" "$status"
rm -f ack
