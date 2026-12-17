[[ aaabc =~ ^a+bc$ ]]; yes=$?
[[ zaaabc =~ ^a+bc$ ]]; start=$?
[[ aaabcz =~ ^a+bc$ ]]; end=$?
[[ AAA =~ ^a+$ ]]; upper=$?
printf 'yes=%s start=%s end=%s upper=%s\n' "$yes" "$start" "$end" "$upper"
