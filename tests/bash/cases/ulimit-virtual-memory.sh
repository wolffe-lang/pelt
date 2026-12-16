limit=$(ulimit -v)
status=$?
case $limit in
    unlimited) shape=limit;;
    ''|*[!0-9]*) shape=invalid;;
    *) shape=limit;;
esac
printf 'virtual=<%s,%s>\n' "$status" "$shape"
