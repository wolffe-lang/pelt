# The shell under test (../sh) runs a function that calls itself through eval
# 2000 levels deep. /bin/sh's ulimit fixes its stack at 8 MiB before the
# exec, so that a host's default stack cannot move the depth. Where
# /bin/sh is pelt (PAX) the row cannot run: pelt has no ulimit yet.
# In the oracle image at 8 MiB, dash completes 5385 levels of this and
# bash --posix 3189. If a later image's shell stops short of 2000, the
# recording is that shell's limit, not pelt's: re-record at a depth
# both complete.
cat > deep.sh <<'EOT'
f() { if [ "$1" -gt 0 ]; then eval "f $(($1 - 1))"; else echo bottom; fi; }
f 2000
echo after
EOT
/bin/sh -c 'ulimit -s 8192 && exec ../sh deep.sh'
echo "status $?"
