cat > lib.sh <<'EOF'
x=1
EOF
. ./lib.sh
set -u
printf '%s\n' "$nope"
printf 'not reached\n'
