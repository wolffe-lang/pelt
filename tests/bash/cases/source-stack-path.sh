mkdir lib
cat > lib/onpath.sh <<'EOF'
printf "%s: 0=<%s> n=<%s> absolute=<%s>\n" path "${BASH_SOURCE[0]#"$PWD"/}" "${#BASH_SOURCE[@]}" "$(case ${BASH_SOURCE[0]} in /*) echo yes;; *) echo no;; esac)"
EOF
PATH=$PWD/lib:/usr/bin:/bin
. onpath.sh
