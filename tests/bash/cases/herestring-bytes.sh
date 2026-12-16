value='a  * b'
/usr/bin/od -An -v -tx1 <<< $value
/usr/bin/od -An -v -tx1 <<< ''
/usr/bin/od -An -v -tx1 <<< 'row
'
