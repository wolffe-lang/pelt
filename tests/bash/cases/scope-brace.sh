a=(x y)
{
    printf '<%s>\n' "${a[]}"; printf 'same-line\n'
    printf 'later-line-inside\n'
}
printf 'after-construct status=%s\n' "$?"
