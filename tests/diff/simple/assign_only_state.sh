(set -a; x=$((1+1)); /bin/sh -c 'echo "set -a: $x"')
(export x; x=$((4)); /bin/sh -c 'echo "export: $x"')
for i in 1 2; do i=$((i+10)); echo "loop $i"; done; echo "after loop $i"
(IFS=$((1)); v=a1b; set -- $v; echo "IFS: $# $1 $2")
(set -- -a -b; OPTIND=$((1)); getopts ab o; echo "OPTIND: $o $OPTIND")
(PATH=/nonexistent; x=$((1)); echo "PATH: $x")
set -- 5; x=$(($1+1)); echo "positional $x"
x=; x=$((x+1)); echo "empty $x"
x=007; y=$((x+1)); echo "octal $y"
x=0x10; y=$((x+1)); echo "hex $y"
x=$((2147483647+1)); echo "past 32 bits $x"
x=$((-9223372036854775807-1)); echo "minimum $x"
x="$((3))"; echo "quoted $x"
x=$((3))y; echo "suffix $x"
x=y$((3)); echo "prefix $x"
x=1; x=$((x*3)); x=$((x-1)); echo "chain $x"
