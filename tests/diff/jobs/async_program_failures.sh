# A program after `&` that cannot be started, or is a script with no `#!`.
{
./none & wait $!; echo "missing: $?"
none-of-this-name & wait $!; echo "not found: $?"
echo 'echo ran' >plain; chmod 644 plain
./plain & wait $!; echo "not executable: $?"
mkdir dir; ./dir & wait $!; echo "a directory: $?"
echo 'echo "ran with $#: $*"; exit 7' >script; chmod 755 script
./script a 'b c' & wait $!; echo "no first line: $?"
} 2>/dev/null
env sh -c 'exit 3' & one=$!
env sh -c 'exit 4' & two=$!
wait $two; echo "second: $?"; wait $one; echo "first: $?"
