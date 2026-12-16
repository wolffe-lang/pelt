EPOCHREALTIME=ignored
case $EPOCHREALTIME in
    *.??????) printf 'assignment=ignored\n';;
    *) printf 'assignment=visible\n';;
esac
unset EPOCHREALTIME
printf 'after-unset=<%s>\n' "${EPOCHREALTIME-unset}"
EPOCHREALTIME=ordinary
printf 'after-assignment=<%s>\n' "$EPOCHREALTIME"
