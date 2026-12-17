line='a
b'
[[ $line =~ ^a.b$ ]]; dot=$?
[[ $line =~ ^b ]]; start=$?
[[ $line =~ a$ ]]; end=$?
[[ $line =~ ^a[^x]b$ ]]; class=$?
[[ $line =~ ^"$line"$ ]]; literal=$?
printf 'dot=%s start=%s end=%s class=%s literal=%s\n' "$dot" "$start" "$end" "$class" "$literal"
