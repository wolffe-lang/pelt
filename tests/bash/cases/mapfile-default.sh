show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

MAPFILE[7]=stale
mapfile < lines
printf 'map=%s\n' "$?"
show "${MAPFILE[@]}"
MAPFILE[7]=again
readarray < lines
printf 'alias=%s\n' "$?"
show "${MAPFILE[@]}"
