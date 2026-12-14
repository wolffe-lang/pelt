value=global
inner() {
    printf 'inner-before=<%s>\n' "$value"
    value=changed
}
outer() {
    local value=outer
    inner
    printf 'outer-after=<%s>\n' "$value"
}
outer
printf 'global-after=<%s>\n' "$value"
