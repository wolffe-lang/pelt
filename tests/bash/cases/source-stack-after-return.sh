cat > lib.sh <<'EOF'
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" lib-top "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
return 0
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" never "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
EOF
. ./lib.sh
printf 'source-status=<%s>\n' "$?"
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" after-source "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
f() { printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" f "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"; }
f
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" after-f "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
g() { . ./lib.sh; printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" g-after-source "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"; }
g
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" after-g "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
