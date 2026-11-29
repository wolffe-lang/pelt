(set -u; x=$((1+1)); echo "nounset: $x")
(set -u; v=4; x=$((v)); echo "nounset, a set name: $x")
(set -x; x=$((1+2)); y="$((3))"; z=$((4))a) 2>&1
