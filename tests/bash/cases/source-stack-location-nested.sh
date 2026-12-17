cat > b.sh <<'EOF'
y=2
printf '%s\n' "$nope"
EOF
cat > a.sh <<'EOF'
x=1
. ./b.sh
EOF
set -u
. ./a.sh
printf 'not reached\n'
