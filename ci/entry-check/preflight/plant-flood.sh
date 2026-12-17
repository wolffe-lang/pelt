# The batch preflight: a stream past its cap.
head -c 2000000 /dev/zero
printf 'preflight ok\n'
printf 'bytes\n' > /out/x
