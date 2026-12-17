show() { printf '%s:' "$#"; for item do printf '<%s>' "$item"; done; printf '\n'; }
v='A B f?'
a=(set)
show ${a[@]:+$v}
show ${a[*]+"$v"}
show "${a[@]:+$v}"
show ${a[@]+one two}
show ${a[*]+"one two"}
unset a
show ${a[*]:-$v}
IFS=:
v='a:b c::d'
show ${a[@]-$v}
show "${a[*]:-$v}"
