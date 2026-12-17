cat > lib.sh <<'EOF'
libfn() { printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" lib-fn "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"; }
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" lib-top "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
EOF
x=$(. ./lib.sh; libfn)
printf '%s\n' "$x"
( . ./lib.sh; libfn )
if command -v libfn >/dev/null; then printf 'parent-has-libfn=<yes>\n'; else printf 'parent-has-libfn=<no>\n'; fi
printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" after "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
