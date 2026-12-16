a[2#101]=five
a[16#f]=fifteen
a[36#z]=thirty-five
printf '<%s,%s,%s,%s>\n' "${a[5]}" "${a[15]}" "${a[35]}" "${a[8#17]}"
