[[ x = x || x = y && x = y ]]; precedence=$?
[[ ( x = x || x = y ) && x = y ]]; grouped=$?
[[ ! x = y ]]; negated=$?
printf 'precedence=<%s> grouped=<%s> negated=<%s>\n' "$precedence" "$grouped" "$negated"
[[ yes == yes || $(printf reached > marker) == '' ]]; first=$?
[[ no == yes && $(printf reached > marker) == '' ]]; second=$?
[ ! -e marker ]; effects=$?
printf 'short-circuit=<%s,%s> effects=<%s>\n' "$first" "$second" "$effects"
