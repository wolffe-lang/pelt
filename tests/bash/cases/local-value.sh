value='two words'
f() {
    local value=$value empty=
    printf 'value=<%s> empty=<%s> empty-set=<%s>\n' "$value" "$empty" "${empty+x}"
}
f
