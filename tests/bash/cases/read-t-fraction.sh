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
start_fifo empty
python3 -I -B ./timed-read-writer.py begin-clock || exit 93
value=old
IFS= read -rt 0.35 value <&4
printf 'fraction=%s value=<%s>\n' "$?" "$value"
python3 -I -B ./timed-read-writer.py check-clock || exit 94
finish_fifo
