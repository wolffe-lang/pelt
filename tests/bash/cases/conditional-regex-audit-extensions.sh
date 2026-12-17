backref='^(a)\1$'
boundary='\babc\b'
word='^\w+$'
space='a\sb'
left='\<abc\>'
perl='(?=a)'
collate='^[[.a.]]$'
[[ aa =~ $backref ]]; br=$?
[[ ' abc ' =~ $boundary ]]; bo=$?
[[ a_b =~ $word ]]; w=$?
[[ 'a b' =~ $space ]]; s=$?
[[ ' abc ' =~ $left ]]; l=$?
[[ a =~ $perl ]]; p=$?
[[ a =~ $collate ]]; c=$?
printf 'backref=%s boundary=%s word=%s space=%s left=%s perl=%s collate=%s\n' "$br" "$bo" "$w" "$s" "$l" "$p" "$c"
