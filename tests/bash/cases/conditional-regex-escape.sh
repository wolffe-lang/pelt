re='\.'
[[ . =~ $re ]]; active=$?
[[ . =~ \. ]]; escaped=$?
[[ . =~ "$re" ]]; quoted=$?
[[ '\.' =~ '\.' ]]; slashed=$?
[[ x =~ [.] ]]; bracket=$?
printf 'active=%s escaped=%s quoted=%s slashed=%s bracket=%s\n' "$active" "$escaped" "$quoted" "$slashed" "$bracket"
