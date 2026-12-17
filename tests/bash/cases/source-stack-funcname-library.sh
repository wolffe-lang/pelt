cat > lib.sh <<'EOF'
lg() {
    printf "%s: src=<%s> func=<%s> line=<%s>\n" lg "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
    h
}
EOF
h() { printf "%s: src=<%s> func=<%s> line=<%s>\n" h "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"; }
. ./lib.sh
printf "%s: src=<%s> func=<%s> line=<%s>\n" after-source "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
lg
