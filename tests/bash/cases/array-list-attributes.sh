declare -ax a=('two words' [4]=last)
a+=(added)
declare -arx b=("${a[4]}" '')
readonly -a c=([3]=protected)
declare -p a b c
