line=a
for n in 1 2 3 4 5 6 7 8 9 10 11 12; do line=$line$line; done
[[ $line! =~ ^(a|aa)+$ ]]; miss=$?
[[ $line =~ ^(a|aa)+$ ]]; match=$?
printf 'bytes=%s miss=%s match=%s whole=%s\n' "${#line}" "$miss" "$match" "${#BASH_REMATCH[0]}"
