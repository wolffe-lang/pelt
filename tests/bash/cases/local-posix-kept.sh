value=global
f() {
    command local value
    printf 'function=<%s,%s>\n' "${value-unset}" "${value+x}"
}
f
printf 'global=<%s>\n' "$value"
