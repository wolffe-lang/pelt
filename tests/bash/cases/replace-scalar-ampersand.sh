value=abcabc
replacement='[&]'
printf 'active=<%s> escaped=<%s> quoted=<%s>\n' \
    "${value/b/[&]}" "${value/b/[\&]}" "${value/b/'[&]'}"
printf 'expanded=<%s> expanded-quoted=<%s>\n' \
    "${value//b/$replacement}" "${value//b/"$replacement"}"
