printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" top "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"
f() { printf "%s: all=<%s> n=%s keys=<%s> 0=<%s> 1=<%s> plus=<%s>\n" f "${BASH_SOURCE[*]}" "${#BASH_SOURCE[@]}" "${!BASH_SOURCE[*]}" "${BASH_SOURCE-unset}" "${BASH_SOURCE[1]-unset}" "${BASH_SOURCE+yes}"; }
g() { f; }
f
g
