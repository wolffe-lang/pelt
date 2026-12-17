re=
[[ abc =~ $re ]]; unquoted=$?
[[ abc =~ "" ]]; quoted=$?
[[ '' =~ ^$ ]]; anchored=$?
[[ '' =~ . ]]; dot=$?
printf 'unquoted=%s quoted=%s anchor=%s dot=%s\n' "$unquoted" "$quoted" "$anchored" "$dot"
