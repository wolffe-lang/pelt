( eval 'x=$((1+))' ) 2>/dev/null || echo "refused bad expression"
( eval 'x=$((1/0))' ) 2>/dev/null || echo "refused division by zero"
( eval 'x=$((1)' ) 2>/dev/null || echo "refused unbalanced"
( eval 'x=$(( (1+2 ))' ) 2>/dev/null || echo "refused unbalanced inside"
( readonly x=1; x=$((2)) ) 2>/dev/null || echo "refused readonly"
echo done
