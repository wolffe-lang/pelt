x=old
(x=new exec echo hi > "$x.exec")
(x=new exit 0 > "$x.exit")
h() { x=new return 0 > "$x.return"; }
h
ls
cat old.exec
echo "x=$x"
