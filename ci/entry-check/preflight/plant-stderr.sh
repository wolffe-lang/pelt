# The batch preflight: an added line of standard error.
printf 'preflight ok\n'
printf 'bytes\n' > /out/x
printf 'noise\n' >&2
