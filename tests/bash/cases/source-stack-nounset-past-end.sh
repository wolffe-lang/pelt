printf 'guarded=<%s>\n' "${BASH_SOURCE[9]-none}"
set -u
printf '%s\n' "${BASH_SOURCE[9]}"
printf 'not reached\n'
