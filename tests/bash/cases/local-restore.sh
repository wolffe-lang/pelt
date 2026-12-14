value=global
inner() {
    local value=inner created=inner
    printf 'inner=<%s,%s>\n' "$value" "$created"
}
outer() {
    local value=outer
    inner
    printf 'outer=<%s,%s>\n' "$value" "${created-unset}"
}
outer
printf 'global=<%s,%s>\n' "$value" "${created-unset}"
