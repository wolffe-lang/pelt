cat > lib.sh <<'EOF'
lf() { eval 'printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" eval-in-lf "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"'; }
eval 'ef() { printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" ef "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"; }'
EOF
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" top "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
eval 'printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" eval-top "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"'
. ./lib.sh
lf
ef
