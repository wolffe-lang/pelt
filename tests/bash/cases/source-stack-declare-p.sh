cat > lib.sh <<'EOF'
declare -p BASH_SOURCE
printf 'lib-status=<%s>\n' "$?"
EOF
declare -p BASH_SOURCE
printf 'top-status=<%s>\n' "$?"
f() { declare -p BASH_SOURCE; printf 'f-status=<%s>\n' "$?"; }
f
. ./lib.sh
