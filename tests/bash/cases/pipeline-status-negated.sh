code() { return "$1"; }
! code 9 | true
printf 'negated-success=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
! true | code 6
printf 'negated-failure=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
