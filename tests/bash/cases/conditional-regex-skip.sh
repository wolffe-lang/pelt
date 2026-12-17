[[ yes =~ (yes) ]]
[[ yes == yes || x =~ $(printf reached > marker) ]]; either=$?
[[ no == yes && x =~ $(printf reached > marker) ]]; both=$?
[ ! -e marker ]; no_effect=$?
printf 'either=%s both=%s no-effect=%s saved=<%s>\n' "$either" "$both" "$no_effect" "${BASH_REMATCH[1]-}"
