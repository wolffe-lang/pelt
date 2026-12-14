value=global
nounset_case() {
    local value
    printf 'nounset-value=<%s>\n' "$value"
}
(set -u; nounset_case)
printf 'nounset-status=<%s>\n' "$?"
readonly value
readonly_case() {
    local value
    printf 'readonly-status=<%s>\n' "$?"
    printf 'readonly-value=<%s>\n' "${value-unset}"
}
readonly_case
printf 'global=<%s>\n' "$value"
