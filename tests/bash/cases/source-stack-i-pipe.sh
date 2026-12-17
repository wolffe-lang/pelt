case $- in *i*) printf 'i-flag=<on>\n';; *) printf 'i-flag=<off>\n';; esac
s=; for e in "${BASH_SOURCE[@]}"; do [ "$e" = "$0" ] && e=\$0; s="$s<$e>"; done; printf "%s: all=%s n=%s plus=<%s>\n" top "$s" "${#BASH_SOURCE[@]}" "${BASH_SOURCE+yes}"
f() { s=; for e in "${BASH_SOURCE[@]}"; do [ "$e" = "$0" ] && e=\$0; s="$s<$e>"; done; printf "%s: all=%s n=%s plus=<%s>\n" f "$s" "${#BASH_SOURCE[@]}" "${BASH_SOURCE+yes}"; }
f
