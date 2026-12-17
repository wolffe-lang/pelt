cat > lib.sh <<'EOF'
printf 'lib line 1\n'
x=1
printf '%s\n' "$nope"
EOF
set -u
. ./lib.sh
printf 'not reached\n'
