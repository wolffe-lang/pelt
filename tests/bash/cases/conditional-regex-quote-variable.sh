re='a.*b'
[[ axb =~ $re ]]; live=$?
[[ axb =~ "$re" ]]; quoted=$?
[[ 'za.*bz' =~ "$re" ]]; literal=$?
line='a b'
re='^a b$'
[[ $line =~ $re ]]; space=$?
printf 'live=%s quoted=%s literal=%s space=%s\n' "$live" "$quoted" "$literal" "$space"
