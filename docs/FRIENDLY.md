# Friendly editing

The friendly editor adds abbreviations, described completion, history events,
syntax colours, a left and right prompt, suggestions, filtered history and extra emacs keys
without changing the POSIX shell language. Enable it at a terminal prompt:

```sh
set +o friendly
```

These options are **on by default** at an interactive terminal prompt, the
line above turns them all off, and each has its own `set +o`.
`friendly` also enables `highlight`, `abbr`, `complete`, `histexpand` and `prompt_friendly`; `set -o highlight` works independently.
`friendly_keys` is on, but does nothing without `friendly`. Both stdin and
stderr must be terminals. Scripts, `-c`, pipes and `--posix` do not use
friendly editing. `TERM=dumb` uses the terminal's ordinary line discipline,
with no suggestions or pager. Vi mode retains its existing keys.

The default is `friendly`, every feature it gates, `suggest` and
`histsearch`, at an interactive shell invoked by any name but `sh`; where it
acts is still a prompt whose stdin and stderr are terminals. Invoked as
`sh` (argv[0]'s basename with a login shell's leading `-` dropped: `sh`,
`-sh`, `/bin/sh`, as PAX starts its shell), friendly is off by default, so
such a session behaves as dash's until it asks: `set -o friendly -o suggest
-o histsearch`, typed at the prompt or set in an `ENV` file, turns them on
there as anywhere. With `--posix`, friendly is off and `set -o friendly`
does not turn it on. The command line's own options come after the default:
`pelt +o friendly` starts with it off, and `sh -o friendly` with it on.

## Options

| option | effect |
|---|---|
| `friendly` | gates all friendly editing and the read-only `bindings` command |
| `friendly_keys` | enables the extra emacs keys, grouped undo and kill ring |
| `suggest` | draws a history, file or command suffix at the end of the line |
| `histsearch` | filters Up/Down by the typed prefix and gives Ctrl-R a history pager |
| `highlight` | colours shell syntax without changing the input |
| `abbr` | expands a command abbreviation on Space or Enter |
| `complete` | describes Tab candidates in a bounded selection pager |
| `histexpand` | expands `!!` and `!$` when you press Enter |
| `prompt_friendly` | default left prompt, optional right function and den status; explicit PS1 wins |

`set +o suggest` disables suggestions; `set +o histsearch` restores ordinary
history movement and readline-style Ctrl-R search. Turning off
`friendly_keys` does not disable suggestions or filtered history. Turning
off `friendly` disables them all. `set -o` lists their current settings
while friendly editing is active.

## Suggestions are not input

A suggestion appears in bright black (SGR 90) after the cursor. It is never
part of the command until accepted: **Enter runs only what you typed**.
Moving into the line removes it. Empty lines have no suggestion. The suffix
is truncated to the remaining screen width and never wraps.

The newest history line with the exact typed line as its prefix wins.
Otherwise the editor offers the first sorted file or command completion.
File names retain the completion engine's quoting. An ambiguous suggestion
is only a guess; Tab inserts a common prefix or offers alternatives.
A leading `!` can match history but is never completed as a command name.
Suggestions never expand `!!` or `!$`; the separate `histexpand` option
handles those only when Enter accepts a command.

At the end of the line:

- Right, End, Ctrl-E and Ctrl-F accept the whole suggestion.
- Alt-F accepts through the next word; Ctrl-Right accepts through the next
  blank-delimited token. For `alpha-beta/gamma`, Alt-F stops after `alpha`
  and Ctrl-Right after `gamma`.
- Acceptance is one undo group when `friendly_keys` is enabled. Unaccepted
  text never enters undo or the kill ring.

## History

`HISTFILE` selects the history file; when unset it defaults to
`$HOME/.sh_history`, read after `ENV`. A command is appended before it
runs. This saves commands that replace the shell or shut the system down
without another prompt. Nothing a command or a prompt waits for asks the
disk to sync: the file and its parent directory are synced once, when the
shell ends by `exit`, the end of input or a hangup (a closed terminal
window, an ssh connection that drops, a shutdown that ends the session).

What that keeps and what it gives up:

- A clean reboot, poweroff, logout or `exec` loses nothing: the kernel
  writes everything back when it unmounts the file system.
- A power cut or a crash loses what the kernel had not yet written back:
  on PAX, at most the last 5 seconds; on Linux's ext4 as mounted by
  default, metadata within 5 seconds and data within about 30.
- Compaction and `fc` retraction replace the file by renaming a new one
  over it. On a journalled file system that writes data before the
  metadata naming it (PAX's ext3, ext4's default `data=ordered`) a crash
  leaves the old file or the new one. On ext2 without a journal a crash
  during a replacement can leave the file empty or lost. A file holding
  fewer than twice `HISTSIZE` entries is not replaced when a shell
  starts, so on such a file system a new shell or terminal pane does not
  open that window each time.
- A crash on a file system without a journal can also leave zeros in the
  file: a block of them where a block's pointer was lost, or a run at its
  end where the file's size reached the disk before its data. pelt passes
  over the lines such a run touches when it ends at a newline, a 512-byte
  boundary or the end of the file; it reads the rest and keeps appending.
  Other NUL shapes and invalid UTF-8 outside the damage remain refused.

A file system that cannot be written cannot keep history at all; a live
system's memory-only home is lost at reboot. When the history file cannot
be created or opened, or is not a history file (bytes that are not text,
such as a binary named by mistake), pelt says so once on standard error,
naming the file, and keeps that shell's history in memory; it says so
once too when an append fails. An empty `HISTFILE` disables the file.
Editing `fc` invocations are removed, while the commands they
run are saved. Simultaneous appends racing a replacement are not
serialized.

Up and Ctrl-P search backward for the prefix you typed before starting the
history walk; Down and Ctrl-N search forward. Returning past the newest
match restores your draft and cursor. With an empty draft this is the usual
history walk. PageUp/PageDown retain their oldest-history/saved-draft keys.

Ctrl-R opens a short list below the prompt. Typing filters it by substring;
Up/Down select a match and Ctrl-R cycles. Enter copies the selection into
the editor **without running it**. Press Enter again to run it. Escape,
Ctrl-G or Ctrl-C closes the list and keeps the original draft. Ctrl-U clears
the search query; Backspace edits it. The list is cleared when it closes.

See [KEYS.md](KEYS.md) for byte encodings and terminal-character precedence.
SGR 90 remains the portable suggestion default, including the PAX framebuffer
palette. `PELT_COLORS` can change it while highlighting is active.


## Syntax colours

Use `set -o highlight`, or enable it with `set -o friendly`. It requires
stdin, stdout and stderr to be terminals. Scripts, `-c`, pipes, `--posix`
and `TERM=dumb` do not get highlighting. `set +o highlight` removes syntax
and suggestion colours at a fully attached terminal; suggestions can still
be shown as plain text. `set +o friendly` turns highlighting off too.

The default palette follows the measured fish 4.9.3 theme, not a green
command convention. A command that resolves is the default foreground;
a name that does not resolve is bright red immediately, even before you
finish typing. Arguments are cyan, comments red, quoted text yellow,
variables bright cyan and separators green. An open quote's delimiter is
bright red. Syntax errors show a coloured offending span and caret before
the ordinary diagnostic. An incomplete command still requests another line.

The display classifier does not expand variables, glob, execute a command
or run a substitution. Substitution bodies are one variable span rather
than recursively highlighted programs. Aliases are not expanded for display.
Command names use the completion engine's builtin/function/PATH census,
taken once per prompt. An explicit path is checked once per distinct
spelling during that prompt. Files created by another process may therefore
need a fresh prompt to change an already cached result.

Colours belong only to drawing. The input buffer, history, undo and kill
ring contain your text, never colour escapes. Full redraw, edits and resize
share the same renderer. Pager rows keep their own plain style, and the
suggestion's style is separate from the line's.

## PELT_COLORS

Set a colon-separated list of `role=value` entries. Values can be a named
16-colour foreground, `idx0` through `idx255`, or `#rrggbb`. Append one of
`+bold`, `+dim` or `+underline` if wanted. For example:

```sh
PELT_COLORS='command=green:argument=cyan:shadow=idx244:error=#ff5050'
```

Names are `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`,
`white`, and their bright forms prefixed with `br`. `normal` and `default`
restore the default foreground and attributes. The default shadow is
`brblack` (SGR 90), not indexed 244 or an RGB grey.

| role | default | fish variable with the equivalent purpose |
|---|---|---|
| `normal` | default | `fish_color_normal` |
| `command` | default | `fish_color_command` |
| `argument` (`param`) | cyan | `fish_color_param` |
| `reserved` | default | `fish_color_command` |
| `quote` | yellow | `fish_color_quote` |
| `quote_open` | brred | `fish_color_error` |
| `variable` | brcyan | `fish_color_operator` |
| `redirection` | cyan+bold | `fish_color_redirection` |
| `comment` | red | `fish_color_comment` |
| `operator` (`end`) | green | `fish_color_end` |
| `error` | brred | `fish_color_error` |
| `unknown` | brred | `fish_color_error` |
| `shadow` (`autosuggestion`) | brblack | `fish_color_autosuggestion` |

These are documented equivalents, not environment-variable aliases.
`TERM=linux` always uses the 16-colour fallback. Elsewhere,
`COLORTERM=truecolor` or `24bit` allows RGB, and a TERM containing
`256color` allows indexed colour. Unsupported colours are mapped to the
nearest standard palette entry; terminal-specific palette changes can alter
how that entry looks. Portable defaults need neither indexed nor RGB colour.

The whole value is checked before drawing. An unknown role or malformed
value produces a warning naming that entry at the next prompt and uses the
complete default palette, never a partially applied theme. Correct or unset
`PELT_COLORS` to stop the warning. Unset roles retain their defaults.

## Abbreviations

```sh
abbr add gs 'git status'
abbr add greet "echo 'hello there'"
abbr list
abbr erase gs
```

An abbreviation replaces a whole, unquoted first word of a command on
**Space or Enter**. Command position after a separator or pipe counts;
arguments, comments, quoted spellings and redirection targets do not.
It is an editor operation, not an alias or script-language expansion.
A literal-next Space does not trigger it. Empty and multi-word replacement
text is allowed. With friendly keys enabled, undo after Space restores the
typed abbreviation and its space; Ctrl-C discards the edit as usual.
`set +o abbr` disables expansion without disabling the other features.
The `abbr` command itself is available only at a friendly terminal prompt.

Records are saved under `$HOME/.pelt/abbr`, one `name<TAB>replacement` per
line. Add and erase write a private, exclusively created temporary file
and rename it over the old file only after a successful write and close.
A failed replacement leaves the old file intact. Separate shells read the
saved records at each prompt. Concurrent writers are last-writer-wins.
Malformed records are ignored; a later valid duplicate wins. Invalid UTF-8,
a non-regular file or a file over 64 KiB yields an empty table. The table
holds at most 256 names, names at most 128 bytes, replacements at most
4096 bytes. Control characters, including tabs/newlines, are rejected.
The file is data, never a script to execute.

## Described completion

Paths after simple `$NAME` or `${NAME}` parameters use the current shell
value for lookup, whether absolute or relative, including spaces. For
example `echo "$HOME/Do` can complete to `echo "$HOME/Documents/` without
replacing `$HOME`. This works in arguments, command paths, assignment
values and redirection targets, with the same executable filtering as
literal paths. Dollars in single quotes or escaped with a backslash stay
literal. Unset or empty path variables offer nothing. Values are not
recursively expanded, and lookup never executes command substitutions or
parameter operators. Here-document bodies receive no shell-word completion.
The ordinary common-prefix completion and file suggestions use the same
lookup rules.

With `complete` enabled, command, variable and final filename components use
ASCII case-insensitive prefix matching, then contiguous substring matching if
there is no prefix match, then ordered subsequence matching if neither exists.
Only the best nonempty family is offered, with byte-sorted ties. For example,
`notes` can find `project_notes.txt`, and `prjnts` can find it when no stronger
match exists. A folded or non-prefix match replaces the typed component with
the actual spelling, retaining the typed path root, simple parameter references,
open quote and text after the cursor. Acceptance is one undoable edit.

Unicode case folding and natural-number sorting are not performed. Hidden names
still require a leading dot, and command paths still filter executables. Quote
changes, escapes or expansions within the component retain prefix-only lookup
rather than replacing shell syntax. Earlier path components are not fuzzy-matched.
Turning off `complete` or `friendly` restores the previous prefix-only behavior;
autosuggestions also retain their existing exact-prefix policy.

With `complete` enabled, an operand of `cd` completes directories only, as
fish's does: `cd al` offers `alpha dir/` and not `alpha.txt`. That holds after
`;`, `|`, `(`, a reserved word, leading assignments or `command`, and
after `-L`, `-P` or `--`. Files are left out before matching, so a directory
that matches only as a substring is still found when a file matches as a
prefix. A word starting with `-` (before `--`), a redirection target and every
other command keep files. `CDPATH` is not searched for candidates. With
`complete` or `friendly` off, `cd` completes files and directories as before.

An ambiguous Tab opens a pager if no further
common prefix can be inserted. Builtins and reserved words have pelt's own
descriptions; file entries show their type and regular-file byte size.
Columns fit the current terminal width, with at most five candidate rows
and a range heading. At most 256 candidates are offered in one pager.

- Tab/Down advances; Shift-Tab/Up goes backward, wrapping at the ends.
- Left/Right moves across columns. PageUp/PageDown moves a page.
- Enter accepts a selected completion **without executing the command**.
  With no selection it just closes the pager. A second Enter runs the line.
- Escape, Ctrl-G or Ctrl-C dismisses it and preserves the line and cursor.
- An ordinary editing key closes the pager and is then handled normally.

Selection only changes a marker in the pager. It does not put a candidate,
a description or a style byte into the edit buffer. Rows use their own
plain style; resize and dismissal clear them and restore the command line.
`set +o complete` restores ordinary common-prefix/second-Tab listing.

For an option word starting with `-`, an **explicit Tab** may run the
literal command at the beginning of the line with `--help`. It does not
run shell aliases, functions or substitutions for that probe, and never
reads man pages. This is execution of that external program: its help
handler can have side effects. Merely highlighting a command or selecting
a candidate never runs it.

The probe has a 50 ms collection budget and a 32 KiB output cap. Late,
oversized or invalid UTF-8 output is discarded; the owned child is stopped
and reaped. Process startup, scheduling and cleanup can add wall time to
the collection deadline. Successful and unsuccessful results are cached
for the current prompt, for at most eight executable paths. No probe or
cache refresh occurs at an idle prompt. Only plain option declarations
are recognized. A command with a completion record (below) is never probed.

## Completion records

With `complete` enabled, a command's arguments can be described by a
completion record: plain data, never run. Tab reads
`$HOME/.pelt/complete/NAME`, where NAME is the literal last component of the
current command's name (after `;`, `|`, `(`, a reserved word, assignments or
`command`; aliases and functions are not looked through), at most once a
line. A record lists subcommands and options with descriptions, which
subcommand an option belongs to, and what an option's value is:

```
pelt-complete	1
files	no
sub	start	Start service
sub	stop	Stop service
opt	-h --help	-	-	Show help
opt	-m --mode	value fast safe	-	Execution mode
opt	--force	-	start	Force start
opt	--config	file	-	Configuration file
```

Fields are separated by one tab. The first line is `pelt-complete`, a tab
and `1`; empty lines and lines starting with `#` are skipped. The records:

- `files` then `yes` or `no`: whether an ordinary argument also completes to
  files (`yes` when absent).
- `sub`, a name and a description: a subcommand, offered until one is typed.
- `opt`, names, a value, its subcommands and a description: one or two
  spellings starting with `-`, separated by a space; the value `-` (none),
  `file`, `dir`, or `value` followed by its words; then `-` (every
  subcommand) or the subcommands the option belongs to.

An option needing a value completes that value in the next word, or after
`=` in `--name=` for listed words. Options are not offered after `--`.
Listed names go through the same matching as files and commands, in byte
order, with their descriptions in the pager. Where the record lists no
name for the word, files (or directories for `dir`) are offered only if the
record allows them. A redirection target always completes files.

Bounds: at most 32768 bytes and 256 records; names of at most 64 bytes
without a space, quote, `=`, `$`, backslash, backquote or control character;
descriptions of at most 120 bytes without a control character. A file that
breaks any bound, or is not UTF-8, is refused whole, and Tab behaves as if
there were no record. The first refused record in a shell is named once on
the terminal. Records are not looked for with `complete` or `friendly` off.

## Previous-command events

`histexpand` recognizes only `!!` (the previous command) and `!$` (its
last shell word, with its original quotes and escapes). It acts at Enter,
after abbreviation expansion, before normal shell parsing and expansion.
The expanded command is echoed, then executed, and that expanded text is
recorded in history. It never replaces the editable buffer, undo or kill
ring. It does not expand recursively inside substituted history text.

Single quotes, a backslash before `!`, and comments protect these events.
Double quotes permit them. Comments do not contribute a last word;
redirection operands do. Other event syntax, including `!23`, `!-2`,
`!prefix` and `^old^new^`, stays literal. With no previous command or word,
pelt prints its own one-line error and keeps the unexpanded line for
editing. Ctrl-C before Enter never expands anything.

Use `set +o histexpand` to leave both forms literal. These features require
`friendly` and the interactive editor; scripts, `-c`, pipes, `--posix` and
`TERM=dumb` remain unchanged.


## Refused execution

An explicit path that cannot be executed answers status 126. At a prompt the
message is `pelt: PATH: permission denied`, including for a directory. Friendly
mode adds one hint for a regular file: `chmod +x 'FILE'` when its executable
mode bits do not permit execution, otherwise `sh 'FILE'` (useful for a shell
script on a noexec mount). The path is shell-quoted; the hint is never run.
A directory gets no script hint. Scripts, `-c`, POSIX mode and friendly-off
prompts get no hint. Script diagnostics retain their line location.

## Friendly prompt

With `friendly` and `prompt_friendly`, an unset-at-start `PS1` gets a
fish-shaped `user@host path> ` prompt. HOME is `~`; intermediate directory
components shorten to their first character (a hidden component keeps its
dot too), with Unicode codepoints kept intact. A failed command adds its
status in brackets; root uses `#`, determined by effective uid, not `USER`.
The foreground is the terminal default, with a bold nonzero status.
A narrow terminal elides the left prefix, keeping the directory tail.
Display identity uses `USER`, else `LOGNAME`, else the effective user id's
entry in `/etc/passwd`; and `HOSTNAME`, else the kernel's node name (on
Linux, `/proc/sys/kernel/hostname`), else `/etc/hostname`, else one bounded
`hostname` invocation. Each falls back to `?`. bash's `\u` and `\h` and
fish's default prompt take the passwd name and the node name and ignore the
environment; pelt asks the environment first, so a console or a login can
name itself. Host identity is cached for the session. These are display
strings, not authentication information.

**An explicitly set `PS1` is never decorated or replaced.** Environment,
startup-file and later assignments count, including an empty string or the
ordinary `$ ` value. Its existing POSIX expansions still apply. Once set,
unsetting it leaves the ordinary empty prompt rather than opting back in.
Assignments inside a command substitution do not change the parent prompt.
`PS2` is unchanged. `set +o prompt_friendly` disables only these prompt
features; `set +o friendly` disables the whole friendly editor. The prompt
option appears in the friendly option listing when no explicit PS1 blocks it.

Define a shell function for the right side:

```sh
prompt_right() { printf 'project'; }
```

It runs once before each primary prompt, using command-substitution
isolation and preserving the last command's status. It is ordinary user
code: it can have external effects, take time or produce large captured
output, just as a `PS1` command substitution can. It is not run by a key,
resize, pager or idle refresh. Its **display** is bounded: at most 1024
codepoints are retained, controls become visible caret text, and at most
one third of the terminal columns is shown, with an ellipsis for overflow.
Below 40 columns it is hidden. It is also hidden when input would overlap,
wrap, or show a suggestion or pager, and cleared before execution. It never
enters the input, history, undo or kill ring. `set +o highlight` also removes
prompt styles. An explicit PS1 suppresses the right hook entirely.

If an executable `den` is on PATH, the friendly prompt runs it directly as
`den status --porcelain` once per primary prompt until it misses two deadlines
in a row in the same directory. It then stops starting the probe there until
a primary prompt observes a different working directory, including when you
leave and return. No prompt-count or elapsed-time retry is made. A completion
within the deadline resets the consecutive-miss count, even if its answer is
rejected. It shows `[vcs:clean]` or
`[vcs:N]`, the number of nonempty porcelain rows, not a branch name or a
count of individual file operations. Collection has a 50 ms deadline and
32 KiB cap. A late, failed, oversized or invalid-UTF-8 answer is rejected;
the last same-directory value is shown dimmed instead. A directory change
invalidates that value. No provider or no successful answer means no
segment. There is no background process or idle cache refresh. Process
startup and cleanup can add wall time beyond the collection deadline.

These features require all three standard descriptors to be terminals.
Scripts, `-c`, pipes, `--posix`, `TERM=dumb`, and an explicitly set `PS1`
keep their existing prompt behavior.
