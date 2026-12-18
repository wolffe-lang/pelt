code() { return "$1"; }
set +o pipefail
code 4 | code 17 | true
printf 'without=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
set -o pipefail
code 4 | code 17 | true
printf 'with=%s stages=<%s>\n' "$?" "${PIPESTATUS[*]}"
