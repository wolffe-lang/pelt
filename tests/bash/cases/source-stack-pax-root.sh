mkdir -p tools
cat > tools/lib.sh <<'EOF'
set -u
PAX_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
EOF
. ./tools/lib.sh
if [ "$PAX_ROOT" = "$PWD" ]; then printf 'root=<cwd>\n'; else printf 'root=<other>\n'; fi
