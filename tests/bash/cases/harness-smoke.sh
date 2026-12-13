if builtin shopt -qo posix; then
    printf 'posix\n'
else
    printf 'default\n'
fi
printf 'argc=%d\n' "$#"
printf '<%s>\n' "$@"
IFS= read -r line < input.txt
(umask 027; printf '%s\n' "$line" > result)
