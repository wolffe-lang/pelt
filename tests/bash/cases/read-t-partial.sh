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
start_fifo partial
value=old
IFS= read -r -t 0.12 value <&4
printf 'partial=%s value=<%s>\n' "$?" "$value"
finish_fifo
