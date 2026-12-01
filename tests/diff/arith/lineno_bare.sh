# A bare LINENO in an arithmetic expression is the variable's value, the
# current line, as $LINENO is (XCU 2.6.4: $((x)) and $(($x)) agree).
echo "a $((LINENO)) $LINENO"
x=$((LINENO + 0)); echo "b $x"
echo "c $(echo $((LINENO)))"
cat <<EOT
d $((LINENO))
EOT
echo "e $((LINENO * 2 - LINENO)) $(($LINENO))"
