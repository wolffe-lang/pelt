value=global
show() {
    printf '<%s,%s>\n' "${value-unset}" "${value+x}"
}
inner() {
    local value
    show
    value=assigned
    local value
    show
}
outer() {
    local value=outer
    inner
    show
}
outer
show
