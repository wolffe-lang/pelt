: > empty
x=old; x=new : > "$x.colon"
x=old; x=new eval : > "$x.eval"
x=old; x=new export z > "$x.export"
x=old; x=new readonly z1 > "$x.readonly"
x=old; x=new unset z2 > "$x.unset"
x=old; x=new set -- a > "$x.set"
x=old; x=new trap - INT > "$x.trap"
x=old; x=new times > "$x.times"
x=old; x=new shift 0 > "$x.shift"
x=old; x=new . ./empty > "$x.dot"
x=old; y=1 x=new : > "$x.last"
x=old; x=new y=1 : > "$x.first"
x=old; x=new : > "$(echo "$x").sub"
for i in 1; do x=old; x=new break > "$x.break"; done
for i in 1; do x=old; x=new continue > "$x.continue"; done
ls | grep -v empty
echo "x=$x"
