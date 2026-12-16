echo -e 'a\tb\n\0101'
echo -E 'a\tb'
echo -e -E 'literal\n'
echo -E -e 'escaped\t'
echo -ne 'a\cignored' not-printed
printf '<continued>\n'
