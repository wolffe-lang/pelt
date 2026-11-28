# the two shells differ; pelt follows dash
readonly r=1
(r=2 : 2>err; echo "after $?")
echo "st $?"
if [ -s err ]; then echo "the message went where 2> sent it"; fi
