# Label rules

Josh's hand edits on 26/11/2026 set these rules. Whimsical's own wrap splits labels at any hyphen
or space, which breaks placeholders and names in the middle.

## Tokens that never split

A line break may not fall inside any of these:

- a placeholder or date pattern: `[dd-mm-yy] {Topic}` stays together as one unit
- a channel or handle: `#ai-team-training`, `@channel`
- a bracketed phrase: `(Google Drive)`, `(1-3 words)`, `(MP4)`
- a hyphenated word: `team-training`, `dd-mm-yy`

Edits Josh made:

| Auto-wrap gave | Josh changed it to |
|---|---|
| `Create folder [dd-mm-` / `yy] {Topic}` | `Create folder` / `[dd-mm-yy] {Topic}` |
| `Post to Slack #ai-` / `team-training` | `Post to Slack` / `#ai-team-training` |
| `AI Team Training (Google` / `Drive)` | `AI Team Training` / `(Google Drive)` |
| caption with the folder name split | the folder name on its own line |

A long quoted sentence (a full Slack message) may break between its words. The tokens inside it
still may not split.

## How the script applies this

`build_ops.py` cuts each label into tokens (protected groups above, or single words). It finds the
fewest lines that fit the shape, then the narrowest width that keeps that line count. That evens
out lines where the words allow it, as Josh did on the event caption
(`Event: "Weekly: all things` / `tools, workflows, training"`). With three short words it cannot:
"Check summary reply" in a parallelogram still comes out as `Check summary` / `reply`. When a lone
word reads badly, put a `\n` in the spec or shorten the label. A `\n` in the spec forces a break. Use it to put a
placeholder on its own line, as Josh did in the Slack caption. The script stops when one token is
longer than a line, or when the label needs more lines than the shape holds.

## Character limits (font size m, 192 px wide)

| Shape | Characters per line | Lines |
|---|---|---|
| rect, cylinder | 21 | 3 |
| parallelogram, trapezoid | 13 | 3 |
| diamond (228×158) | 12 | 2 |
| pill | 16 | 2 |

Round 1 of the evals lowered the parallelogram limit from 15 and the diamond limit from 14. Whimsical
wrapped "Josh approves?" (14) in a diamond and "Check summary reply" to 3 lines in a parallelogram.

## Markdown in labels

Whimsical reads labels as Markdown. A `*` vanishes or turns text italic, and so does `_text_`. A
backslash escape shows the backslash on the board. Wrap such values in backticks, for example
`` `0 4 * * *` `` for a cron string. The script treats a backtick span as one token and stops when
it finds a bare `*` or `_text_`. A snake_case name such as `thread_ts` is safe.

## Joiners

A lone `/`, `+`, `&`, `-` or `→` stays on the line of the word before it, so no line starts with
one ("Google Calendar /" then "Meet Ends").

Captions (font size s): about 40 characters per line at 264 px, 48 at 312 px.

These limits come from what Whimsical wrapped on the training board. They are estimates. If a
snapshot shows a different wrap, correct the constants in the script.
