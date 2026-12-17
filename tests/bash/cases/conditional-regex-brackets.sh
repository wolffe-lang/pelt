[[ '-Ty9' =~ ^[-[:upper:]][A-Z][^0-9][[:digit:]]$ ]]; yes=$?
[[ '-T99' =~ ^[-[:upper:]][A-Z][^0-9][[:digit:]]$ ]]; no=$?
[[ '|' =~ ^[()|]$ ]]; pipe=$?
[[ '(' =~ [()] ]]; paren=$?
[[ ']' =~ []] ]]; close=$?
printf 'yes=%s no=%s pipe=%s paren=%s close=%s\n' "$yes" "$no" "$pipe" "$paren" "$close"
