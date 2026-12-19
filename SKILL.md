---
name: whimsical-workflow-board
description: Draw an automation or business workflow as a Whimsical board in the Praxis house style (left-to-right, role-coloured shapes, elbow connectors, clean line breaks). Use this whenever someone asks for a workflow, automation, process, pipeline or "how X triggers Y" diagram in Whimsical, wants an n8n/Make/Zapier flow drawn, or asks to restyle or rebuild an existing Whimsical flow, even when they do not say "style" or name this skill.
---

# Whimsical workflow board

Turn a workflow brief into one Whimsical board that matches the Praxis reference board
"Personal Branding Content Calendar Creation workflow". A script computes every coordinate and
every line break, so the board does not depend on Whimsical's auto-layout. Auto-layout clips text
in pill shapes and wraps labels in the middle of tokens such as `[dd-mm-yy]` or `#channel-name`.

## Files

- `references/style-key.md`: the role table (shape, colour, fill per role), connector kinds, spacing.
  Read it before you write a spec.
- `references/label-rules.md`: how labels and captions break across lines. Read it when a label is
  longer than about 20 characters or holds a placeholder, channel, bracket or quoted name.
- `scripts/build_ops.py`: spec in, Whimsical `edit_board` operations out. Run `--help` for the spec format.
- `assets/example-spec.json`: a complete spec (Google Meet to Drive to Slack) to copy from.

## Process

1. **Assumptions.** List what the diagram assumes: trigger, each step, each decision and its
   branches, where data is stored, where the board goes (Private or a team folder). Ask only where
   an answer changes the diagram. A step the brief does not state (for example a filter check after
   a trigger) is allowed when the workflow cannot run without it, but flag it in the report.

2. **Spec.** Write a JSON spec in the scratchpad. One node per step, each with a `role` from the
   style key, a `col` (left to right, the main path) and a `row` (0 = main row, -1/1 for items that
   fan out, 2 for side branches such as stored data or a "no" path). Put long detail (a full message,
   an event name) in a `caption`, not in the node. Keep node labels to two or three short lines.

3. **Build.** Run:

   ```bash
   uv run --python 3.12 <skill-dir>/scripts/build_ops.py <spec.json> > <ops.json>
   ```

   The script has no dependencies. Where `uv` cannot run (it crashes inside the Claude Code
   sandbox on macOS), `python3 <skill-dir>/scripts/build_ops.py <spec.json>` works the same with
   Python 3.12 or newer.

   The script stops with a message when a token is too long for its shape, a label needs more
   lines than the shape holds, or two objects overlap. Fix the spec (shorter label, wider node via
   `width`, a manual `\n`, another row) and run it again. Do not hand-edit coordinates in the output.

4. **Board.** If the person gives a Whimsical link, `fetch` it first: a folder link means a new
   board inside that folder (`parent_id`), a board link means rebuild that board. Load the Whimsical tools in one ToolSearch call (`create_resource`, `edit_board`,
   `fetch`). Make the board with `create_resource(resource_type: "board", title: ...)`. Use
   `parent_id` when the person names a folder or team space. Then send the whole `operations` array
   from the output in one `edit_board(board_id, operations)` call.

5. **Check.** `fetch(id, image: true)` and look for: text clipped by a shape, a token split across
   lines, objects that overlap, a connector that ends in empty space, leftover objects. Fix and fetch
   again until none remain.

6. **Report.** Give the board link, the role colour key in one line, and every flagged step.

## Rebuilding or restyling a board

Fetch the board with `detail: "detailed"` and `expand_groups: true`. Delete every shape by its own
ID, including each member of a group. Deleting a group keeps its members on the board, and a
rebuild that skips them leaves stray shapes. Then build as above.

## When the person edits the board by hand

Fetch it again with `detail: "detailed"` and compare each label, position and size with the spec.
Hand edits show the house style better than any rule here. Report each difference and add any new
rule to `references/label-rules.md` or `references/style-key.md`.

## Traps seen in practice

- No groups, frames, titles, legends or tables on the board. Josh rejected a board with them as
  substandard. A schema goes in a `data` node or a caption.

- `add_board_content` flowcharts use auto-layout and their own sizes. They cannot match the house
  style. Use `edit_board` with the script's explicit coordinates.
- A long back-edge (for example "message links to folder") cuts across a fan-out. Write it as a
  caption instead.
- Whimsical groups shapes built with `edit_board` into an inferred flowchart. The board works as normal,
  but a later rebuild must still delete each member by its own ID, and a detailed fetch may report
  a caption "overlapping" that invisible group box. Trust the snapshot for overlaps.
- Whimsical has no Google or Slack app icons. Show the app through the role colour and the label.
