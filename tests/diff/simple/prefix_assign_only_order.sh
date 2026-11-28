# the two shells differ; pelt follows dash
x=old; x=new y=1 > "$x.first"
x=old; y=1 x=new > "$x.last"
x=old; x=new > "$x.one"
ls
echo "x=$x"
