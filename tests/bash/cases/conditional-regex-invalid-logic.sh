bad='('
[[ ! x =~ $bad ]]; negated=$?
[[ x =~ $bad || yes == yes ]]; either=$?
[[ x =~ $bad && yes == yes ]]; both=$?
[[ yes == yes && x =~ $bad ]]; right=$?
printf 'negated=%s either=%s both=%s right=%s\n' "$negated" "$either" "$both" "$right"
