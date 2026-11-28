echo cat > catter
x=old; x=new eval cat <<END
eval $x
END
x=old; x=new . ./catter <<END
dot $x
END
x=old; y=1 x=new eval cat <<END
last $x
END
x=old; x=new y=1 eval cat <<END
first $x
END
x=old; x=new : <<END
$(echo "colon $x" > seen)
END
cat seen
echo "x=$x"
