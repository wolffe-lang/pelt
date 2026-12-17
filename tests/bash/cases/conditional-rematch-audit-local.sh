[[ global =~ (global) ]]
shadow() {
    local -a BASH_REMATCH=(local local)
    [[ inside =~ (inside) ]]; match=$?
    printf 'status=%s inner=<%s>\n' "$match" "${BASH_REMATCH[1]-}"
}
shadow
printf 'global=<%s>\n' "${BASH_REMATCH[1]-}"
