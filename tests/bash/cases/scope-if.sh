a=(x y)
if true; then
    printf '<%s>\n' "${a[]}"
    printf 'later-line-inside\n'
fi
printf 'after-construct status=%s\n' "$?"
