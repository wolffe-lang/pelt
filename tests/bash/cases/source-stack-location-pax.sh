mkdir -p tools
cat > tools/lib.sh <<'EOF'
# shared
set -u
R=$(cd "$(dirname "${NOPE_DIR}")/.." && pwd)
printf 'after=<%s>\n' "$?"
EOF
. ./tools/lib.sh
printf 'outer=<%s>\n' "$?"
