value='from fd 3'
IFS= read -r line 3<<< "$value" <&3
printf 'alternate=<%s>\n' "$line"
IFS= read -r line <<EOF <<< 'last wins'
first input
EOF
printf 'ordered=<%s>\n' "$line"
IFS= read -r line <<< "~"
printf 'quoted=<%s>\n' "$line"
IFS= read -r line <<< ~
if [ "$line" = "$HOME" ]; then printf 'tilde=home\n'; fi
