a=(first [4]=x)
v=' y z'
a[4]+=$v
a[7]+=new
a+=tail
a[-1]+=last
printf '<%s,%s,%s>\n' "$a" "${a[4]}" "${a[7]}"
