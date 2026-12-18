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
start_fifo resume
first=old second=old
IFS= read -r -t 0.12 first <&4
printf 'timeout=%s first=<%s>\n' "$?" "$first"
: > release-writer
IFS= read -r -t 1 second <&4
printf 'resume=%s second=<%s>\n' "$?" "$second"
finish_fifo
