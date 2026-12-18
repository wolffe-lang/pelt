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
start_fifo later
value=sentinel
IFS= read -r -t 0 value <&4
printf 'probe=%s untouched=<%s>\n' "$?" "$value"
: > release-writer
IFS= read -r value <&4
printf 'after-empty=%s value=<%s>\n' "$?" "$value"
finish_fifo
