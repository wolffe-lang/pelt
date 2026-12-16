a[2]=two
( printf 'read=<%s>\n' "${a[-4]}"; printf 'read-status=%s\n' "$?" )
printf 'reader=%s\n' "$?"
( a[-4]=bad; printf 'write-status=%s zero=<%s>\n' "$?" "$a" )
printf 'writer=%s\n' "$?"
