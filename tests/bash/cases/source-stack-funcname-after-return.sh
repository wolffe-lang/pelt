cat > lib.sh <<'EOF'
printf "%s: src=<%s> func=<%s> line=<%s>\n" lib-top "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
return 0
EOF
. ./lib.sh
printf "%s: src=<%s> func=<%s> line=<%s>\n" after-source "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
f() { printf "%s: src=<%s> func=<%s> line=<%s>\n" f "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"; }
f
g() { . ./lib.sh; printf "%s: src=<%s> func=<%s> line=<%s>\n" g-after-source "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"; }
g
printf "%s: src=<%s> func=<%s> line=<%s>\n" after-g "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
