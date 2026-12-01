# What ?: keeps: an assignment in the middle operand, one in parentheses
# in the third, a conditional as an assignment's value, and conditionals
# nested to the right or in the middle.
y=7; x=$((1 ? y=3 : 4)); echo "a $x $y"
y=7; x=$((0 ? y=3 : 4)); echo "b $x $y"
y=7; x=$((0 ? 4 : (y=3))); echo "c $x $y"
y=7; x=$((1 ? 4 : (y=3))); echo "d $x $y"
y=7; x=$((y = 0 ? 4 : 5)); echo "e $x $y"
echo "f $((0 ? 1 : 0 ? 2 : 3)) $((1 ? 0 ? 5 : 6 : 7)) $((0 ? 1 : 2 ? 3 : 4))"
echo "g $((0 ? 1 : 2 || 0)) $((1 ? 1 : 0 && 0)) $((0 ? 1 : -2 * 3))"
