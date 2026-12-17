mkfifo ack || exit 2
tee >(IFS= read -r line; printf '%s\n' "$line" > ack) >/dev/null <<'DATA'
tee data
DATA
fore=$?
id=$!
IFS= read -r answer < ack
wait "$id"
status=$?
printf 'tee-status=<%s>\ndelivered=<%s>\nwait=<%s>\n' "$fore" "$answer" "$status"
rm -f ack
