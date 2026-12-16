present=
[[ -f witness.txt ]]; file=$?
[[ -d . ]]; dir=$?
printf 'file=<%s> dir=<%s>\n' "$file" "$dir"
[[ -v present ]]; yes=$?
[[ -v never_set ]]; no=$?
printf 'present=<%s> absent=<%s>\n' "$yes" "$no"
[[ a < b ]]; printf 'order=<%s>\n' "$?"
