# The batch preflight: a changed file mode.
printf 'preflight ok\n'
printf 'bytes\n' > /out/x
chmod 600 /out/x
