printf '%s\n' 'regular line' > input.txt
exec 4<input.txt
value=sentinel
IFS= read -r -t 0 value <&4
printf 'file-probe=%s untouched=<%s>\n' "$?" "$value"
IFS= read -r -t 0.12 value <&4
printf 'file-read=%s value=<%s>\n' "$?" "$value"
exec 4<&-
