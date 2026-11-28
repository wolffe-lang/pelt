x=old
x=new y=1 cat > "$x.first" </dev/null
y=1 x=new cat > "$x.last" </dev/null
x=new cat > "$x.one" </dev/null
x=new y=1 read z > "$x.read" </dev/null
f() { :; }
x=new y=1 f > "$x.func"
x=new y=1 command : > "$x.command"
ls
x=new y=1 cat <<END
first $x
END
y=1 x=new cat <<END
last $x
END
echo "x=$x"
