n=5
echo "tilde $((~1)) $(( ~ 0 ))"
echo "newline $((1 +
2))"
echo "tab $((1	+	2))"
echo "nested $(( (1+2)*(3+4) ))"
echo "close $((1+(2))) $(((1)+(2))) $(( ((1)) ))"
echo "glob $((2*3)) $((7>1?1:2))"
echo "names $((n*n)) $((n+=1)) $n"
echo "operators $((1<<4)) $((-1<0)) $((5&3|8^1)) $((1&&0||1)) $((!0))"
echo "bases $((0x10)) $((010))"
