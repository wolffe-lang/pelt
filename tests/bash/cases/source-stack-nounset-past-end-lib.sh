cat > lib.sh <<'EOF'
lf() {
    printf '%s\n' "${BASH_SOURCE[9]}"
}
EOF
. ./lib.sh
set -u
lf
printf 'not reached\n'
