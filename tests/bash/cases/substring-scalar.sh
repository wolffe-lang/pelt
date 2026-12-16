value=abcdef
off=1
printf 'positive=<%s,%s,%s>\n' "${value:off+1:2}" "${value:4}" "${value:9:2}"
printf 'negative=<%s,%s,%s>\n' "${value: -3}" "${value:1:-1}" "${value:(-2):1}"
printf 'empty=<%s>\n' "${value:2:0}"
