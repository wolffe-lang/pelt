(set -e; x=$((1/0)); echo no) 2>/dev/null || echo "set -e, division by zero: refused"
(set -e; x=$((0)); echo "set -e, zero: yes")
(set -e; x=0; echo "set -e, literal: yes")
(readonly x=1; x=$((2))) 2>/dev/null || echo "readonly refused"
x=$(( $(echo 2) * 3 )); echo "substitution $x $?"
x=$(( $(exit 3) + 1 )); echo "substitution status $x $?"
false; x=$((1)); echo "after false $?"
false; x=7; echo "after false, literal $?"
(x=$((1+))) 2>/dev/null || echo "bad expression refused"
(set -u; y=4; x=$((y+1)); echo "set -u, set $x")
