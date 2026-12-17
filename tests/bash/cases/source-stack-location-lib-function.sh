cat > lib.sh <<'EOF'
lf() {
    printf '%s\n' "$nope"
}
EOF
set -u
. ./lib.sh
lf
printf 'not reached\n'
