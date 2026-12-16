value='a*b aXb a*b'
pattern='a*b'
printf 'literal=<%s> pattern=<%s>\n' "${value//"$pattern"/x}" "${value/$pattern/x}"
empty=
printf 'empty=<%s> star=<%s>\n' "${empty/a/x}" "${value//*//}"
