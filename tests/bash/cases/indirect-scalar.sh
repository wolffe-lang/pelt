target='two words'
ref=target
printf 'scalar=<%s>\n' "${!ref}"
ref=2
printf 'position=<%s>\n' "${!ref}"
ref=unset_name
printf 'unset-target=<%s>\n' "${!ref}"
