# The shell under test (../sh) runs a file that sources itself with .
# 3000 levels deep. /bin/sh's ulimit fixes its stack at 8 MiB before the
# exec, so that a host's default stack cannot move the depth. Where
# /bin/sh is pelt (PAX) the row cannot run: pelt has no ulimit yet.
# In the oracle image at 8 MiB, dash completes 6007 levels of this and
# bash --posix 3986. If a later image's shell stops short of 3000, the
# recording is that shell's limit, not pelt's: re-record at a depth
# both complete.
cat > d.sh <<'EOT'
if [ "$k" -gt 0 ]; then k=$((k - 1)); . ./d.sh; else echo bottom; fi
EOT
cat > deep.sh <<'EOT'
k=3000; . ./d.sh
echo after
EOT
/bin/sh -c 'ulimit -s 8192 && exec ../sh deep.sh'
echo "status $?"
