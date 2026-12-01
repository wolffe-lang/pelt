# After an assignment to LINENO, bash --posix keeps setting it to the
# line and dash keeps the value assigned; XCU 2.5.3 allows either. pelt
# follows bash for $LINENO, and a bare LINENO in arithmetic agrees.
LINENO=40
echo "a $LINENO $((LINENO))"
echo "b $LINENO $((LINENO))"
