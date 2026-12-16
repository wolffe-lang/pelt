case $SECONDS in ''|*[!0-9]*) printf 'initial=invalid\n';; *) printf 'initial=decimal\n';; esac
SECONDS=40
start=$SECONDS
/usr/bin/sleep 1.1
finish=$SECONDS
if [ "$start" -ge 40 ] && [ "$finish" -gt "$start" ]; then
    printf 'reset-and-advance=yes\n'
else
    printf 'reset-and-advance=no\n'
fi
