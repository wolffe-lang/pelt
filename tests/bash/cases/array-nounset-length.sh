set -u
a=('')
printf 'empty=%s\n' "${#a[0]}"
printf 'missing=%s\n' "${#a[1]}"
