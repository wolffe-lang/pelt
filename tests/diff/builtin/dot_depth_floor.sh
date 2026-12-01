# The shell under test (../sh) runs a file that sources itself with .
# 25 levels deep. /bin/sh's ulimit fixes its stack at 8 MiB before the
# exec, so that a host's default stack cannot move the depth. Where
# /bin/sh is pelt (PAX) the row cannot run: pelt has no ulimit yet.
cat > d.sh <<'EOT'
if [ "$k" -gt 0 ]; then k=$((k - 1)); . ./d.sh; else echo bottom; fi
EOT
cat > deep.sh <<'EOT'
k=25; . ./d.sh
echo after
EOT
/bin/sh -c 'ulimit -s 8192 && exec ../sh deep.sh'
echo "status $?"
