code() { return "$1"; }
code 7 | /usr/bin/false | true
printf 'code=%s first=%s second=%s last=%s count=%s\n' "$?" "${PIPESTATUS[0]}" "${PIPESTATUS[1]}" "${PIPESTATUS[2]}" "${#PIPESTATUS[@]}"
