part='a+b'
[[ 'a+b free' =~ ^"$part"[[:space:]]f.*$ ]]; yes=$?
[[ 'aaab free' =~ ^"$part"[[:space:]]f.*$ ]]; no=$?
[[ 'initial string tail' =~ ^"initial string" ]]; anchored=$?
[[ 'initial string tail' =~ "^initial string" ]]; literal=$?
[[ ']' =~ ["]"] ]]; close=$?
printf 'yes=%s no=%s anchor=%s literal=%s qclose=%s\n' "$yes" "$no" "$anchored" "$literal" "$close"
