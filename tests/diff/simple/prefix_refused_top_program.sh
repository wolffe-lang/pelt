# the two shells differ; pelt follows dash
readonly r=1
a=0
unset b
trap 'echo "trap: a=$a b=${b-unset}"' EXIT
a=1 b=1 r=2 cat </dev/null
echo "not reached: a=$a b=${b-unset}"
