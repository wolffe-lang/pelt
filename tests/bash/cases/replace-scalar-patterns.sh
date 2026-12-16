value=abaaca
printf 'first=<%s> all=<%s> prefix=<%s> suffix=<%s>\n' \
    "${value/a/X}" "${value//a/X}" "${value/#a/X}" "${value/%a/X}"
printf 'unmatched=<%s> longest=<%s> deleted=<%s>\n' \
    "${value/z/X}" "${value/a*a/X}" "${value//a/}"
