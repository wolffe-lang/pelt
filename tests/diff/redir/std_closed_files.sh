# With a standard descriptor closed at the start, a file the shell opens never
# takes its place: what is written to the closed one is lost, not put in the
# file, and a read of a closed standard input does not read the file.
../sh -c 'exec 3>kept; echo lost; echo "status $?" >&3' >&-
echo "1: $(cat kept)"
../sh -c 'exec 3>kept; echo lost >&2; echo "status $?" >&3' 2>&-
echo "2: $(cat kept)"
../sh -c 'exec 3>kept; no_such_command_here; echo "status $?" >&3' 2>&-
echo "2, a message: $(cat kept)"
echo from-the-file >data
../sh -c 'exec 3<data; if read x; then echo "read [$x]"; else echo "no input [$x]"; fi' <&-
