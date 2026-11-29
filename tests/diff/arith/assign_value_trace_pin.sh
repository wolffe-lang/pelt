# the two shells differ; pelt follows dash
(set -x; x=$((1+2)) sh -c 'echo "traced prefix: $x"') 2>&1
(set -x; x=$((1+2)) y=$((4)) sh -c 'echo "traced prefixes: $x $y"') 2>&1
