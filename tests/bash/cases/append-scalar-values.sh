value=outer
value+=' two words'
value+=" <$value>"
printf 'set=<%s>\n' "$value"
unset value
value+=' from unset'
empty=
empty+=' from empty'
printf 'unset=<%s> empty=<%s>\n' "$value" "$empty"
