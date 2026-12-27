start_fifo() {
    mkfifo data.fifo || exit 90
    python3 -I -B ./timed-read-writer.py "$1" &
    writer=$!
    exec 4<data.fifo
    python3 -I -B ./timed-read-writer.py await-ready || exit 91
}
finish_fifo() {
    : > release-writer
    wait "$writer" || exit 92
    exec 4<&-
}
start_fifo eof
value=old after=old
IFS= read -r -t 1 value <&4
printf 'eof=%s final=<%s>\n' "$?" "$value"
IFS= read -r -t 1 after <&4
printf 'already-eof=%s value=<%s>\n' "$?" "$after"
finish_fifo
