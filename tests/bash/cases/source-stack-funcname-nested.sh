cat > b.sh <<'EOF'
printf "%s: src=<%s> func=<%s> line=<%s>\n" b "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
EOF
cat > a.sh <<'EOF'
printf "%s: src=<%s> func=<%s> line=<%s>\n" a-before "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
. ./b.sh
printf "%s: src=<%s> func=<%s> line=<%s>\n" a-after "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
EOF
printf "%s: src=<%s> func=<%s> line=<%s>\n" top-before "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
. ./a.sh
printf "%s: src=<%s> func=<%s> line=<%s>\n" top-after "${BASH_SOURCE[*]}" "${FUNCNAME[*]-unset}" "${BASH_LINENO[*]-unset}"
