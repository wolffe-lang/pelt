a=(x y)
for k in 1 2; do
    printf '<%s>\n' "${a[]}"
    printf 'later-line-inside=%s\n' "$k"
done
printf 'after-construct status=%s\n' "$?"
