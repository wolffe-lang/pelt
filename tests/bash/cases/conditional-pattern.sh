pattern='a*s'
[[ atlas == a*s ]]; first=$?
[[ atlas != a*s ]]; second=$?
printf 'glob=<%s> negated=<%s>\n' "$first" "$second"
[[ atlas = $pattern ]]; variable=$?
[[ atlas == "$pattern" ]]; quoted=$?
[[ atlas == @(alpha|atlas) ]]; extended=$?
[[ 'a*tail' == 'a*'t* ]]; mixed=$?
printf 'variable=<%s> quoted=<%s> extglob=<%s> mixed=<%s>\n' "$variable" "$quoted" "$extended" "$mixed"
