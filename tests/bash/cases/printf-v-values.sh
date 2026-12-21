# Without assignment support the first printf writes -v, not silence.
printf -v out '<%s>\n' 'two words' three
printf 'value=[%s]\n' "$out"
printf -v joined '%b!' 'one\ctwo'
printf 'cut=<%s>\n' "$joined"
printf -v zero 'before\000after'
printf 'nul=<%s>\n' "$zero"
printf -vempty ''
printf 'empty=%s\n' "${empty+set}"
printf -v dash -- '-%s' yes
printf 'dash=<%s>\n' "$dash"
