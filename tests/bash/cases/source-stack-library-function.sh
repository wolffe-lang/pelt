cat > lib.sh <<'EOF'
lg() {
    printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" lg "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
    h
}
EOF
h() { printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" h "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"; }
. ./lib.sh
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" after-source "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
lg
