cat > lib.sh <<'EOF'
printf 'one\n'
printf 'two\n'
printf 'three\n'
printf 'four\n'
if then fi
printf 'six\n'
EOF
. ./lib.sh
printf 'status=<%s>\n' "$?"
