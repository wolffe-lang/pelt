cat > here.sh <<'EOF'
printf "%s: 0=<%s> n=<%s> absolute=<%s>\n" cwd "${BASH_SOURCE[0]#"$PWD"/}" "${#BASH_SOURCE[@]}" "$(case ${BASH_SOURCE[0]} in /*) echo yes;; *) echo no;; esac)"
EOF
PATH=/usr/bin:/bin
. here.sh
