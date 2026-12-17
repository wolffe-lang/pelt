[[ aaabbccc =~ ^a{3}b{2,4}c{2,}$ ]]; yes=$?
[[ aabbbccc =~ ^a{3}b{2,4}c{2,}$ ]]; no=$?
[[ b =~ ^a?b*$ ]]; zero=$?
printf 'yes=%s no=%s zero=%s\n' "$yes" "$no" "$zero"
