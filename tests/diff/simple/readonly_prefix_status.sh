# the two shells differ; pelt follows dash
readonly r=1
(r=2 cat </dev/null)
echo "st $?"
r=2 cat </dev/null
echo after
