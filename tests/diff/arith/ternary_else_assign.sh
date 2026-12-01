# The third operand of ?: is a conditional expression, not an assignment
# (ISO C 6.5.15, which XCU 1.1.2.1 adopts): an assignment there is
# refused whichever operand the condition picks.
y=7; (x=$((0 ? 4 : y=3)); echo "a x=$x y=$y") 2>/dev/null || echo "a refused"
y=7; (x=$((1 ? 4 : y=3)); echo "b x=$x y=$y") 2>/dev/null || echo "b refused"
y=7; (x=$((0 ? 4 : y+=3)); echo "c x=$x y=$y") 2>/dev/null || echo "c refused"
y=7; (x=$((1 ? 2 : 0 ? 4 : y=3)); echo "d x=$x y=$y") 2>/dev/null || echo "d refused"
