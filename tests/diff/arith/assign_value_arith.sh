v=12345
x=$((1+2)); echo "plain $x"
x="$((1+2))"; echo "quoted $x"
x=$(( $((1)) + 2 )); echo "nested $x"
x=$(($v+1)); echo "dollar inside $x"
x=$((v)); echo "name $x"
x=$((0)); echo "zero $x"
x=$((-5)); echo "negative $x"
x=$((123456789012)); echo "twelve digits $x"
x=$((1)) y=$((x+1)); echo "the next one reads it $x $y"
x=$((2>1)); echo "comparison $x"
i=7; i=$((i+1)); echo "counter $i"
x=$((1+
2)); echo "newline $x"
