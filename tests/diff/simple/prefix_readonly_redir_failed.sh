# the two shells differ; pelt follows dash
readonly r=1
(r=2 : > made > /nonexistent/f; echo "after $?")
echo "st $?"
ls
