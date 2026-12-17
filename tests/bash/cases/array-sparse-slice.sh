show() { printf '%s:' "$#"; for x do printf '<%s>' "$x"; done; printf '\n'; }

a=([2]=two [5]='' [12]=twelve [16]=sixteen)
show "${a[@]:3:2}"
show "${a[@]:0:2}"
show "${a[@]: -5}"
i=4
IFS=:
show "${a[*]:i+1:1+1}"
show "${a[@]:2:0}"
show "${a[@]:17:1}"
