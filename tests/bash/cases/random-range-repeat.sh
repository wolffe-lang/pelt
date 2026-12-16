RANDOM=2718
a=$RANDOM b=$RANDOM c=$RANDOM
RANDOM=2718
x=$RANDOM y=$RANDOM z=$RANDOM
bounded=yes
for n in "$a" "$b" "$c" "$x" "$y" "$z"; do
    case $n in
        ''|*[!0-9]*) bounded=no;;
        *) if [ "$n" -gt 32767 ]; then bounded=no; fi;;
    esac
done
printf 'bounded=%s\n' "$bounded"
if [ "$a:$b:$c" = "$x:$y:$z" ] && { [ "$a" != "$b" ] || [ "$a" != "$c" ]; }; then
    printf 'repeat-nonconstant=yes\n'
else
    printf 'repeat-nonconstant=no\n'
fi
