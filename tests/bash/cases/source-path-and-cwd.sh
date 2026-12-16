PATH=./lib:/usr/bin:/bin
source part.sh
printf 'path=<%s,%s>\n' "$?" "$from_source"
unset from_source
source cwd-only.sh
printf 'cwd=<%s,%s>\n' "$?" "$from_source"
