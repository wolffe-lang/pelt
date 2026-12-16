spaced='two  words'
literal='*.txt'
blank=
[[ $spaced == 'two  words' ]]; printf 'spaces=<%s>\n' "$?"
[[ $literal == '*.txt' ]]; printf 'glob=<%s>\n' "$?"
[[ $blank == '' ]]; printf 'empty=<%s>\n' "$?"
