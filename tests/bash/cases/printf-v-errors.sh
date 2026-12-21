printf -v 'bad-name' '%s' no
printf 'identifier=%s\n' "$?"
printf -v 'a[]' '%s' no
printf 'empty-index=%s\n' "$?"
printf -v
printf 'missing-name=%s\n' "$?"
printf -v new
printf 'missing-format=%s set=<%s>\n' "$?" "${new+yes}"
readonly lock=keep
printf -v lock '%s' no
printf 'readonly=%s value=<%s>\n' "$?" "$lock"
readonly -a fixed=([1]=keep)
printf -v 'fixed[1]' '%s' no
printf 'readonly-array=%s value=<%s>\n' "$?" "${fixed[1]}"
printf -v 'fixed[-9]' '%s' no
printf 'bad-index=%s\n' "$?"
printf -v partial 'pre%Z'
printf 'format=%s value=<%s>\n' "$?" "$partial"
printf -v number '%d!' nonnumber
printf 'number=%s value=<%s>\n' "$?" "$number"
