# A shell that is to read its commands from a closed standard input.
../sh <&-; echo "status $?"
../sh -s <&-; echo "status $?"
