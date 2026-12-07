# Style key

Source: Praxis board "Personal Branding Content Calendar Creation workflow"
and Josh's hand edits to "Weekly Training Meet to Drive and Slack" (26/11/2026).

## Node roles

| Role | Use it for | Shape | Colour (Whimsical key) | Fill | Size |
|---|---|---|---|---|---|
| `start` | Trigger or entry point | rect | Slate (`default`) | fill | 192×96 |
| `step` | Ordinary action: create, copy, move, call, build or format something (a payload, a message, a file) | rect | White (`white`) | outline | 192×96 |
| `optional` | Draft or optional action | rect | White | dashes | 192×96 |
| `decision` | Yes/no check | diamond | Smoke (`light-gray`) | outline | 228×158 |
| `approval` | Human approval gate | diamond | Mint (`green`) | outline | 228×158 |
| `analysis` | Read data to get an answer: extract, classify, score, verify, check a reply. Not for building or formatting output (that is `step`) | parallelogram | Blue (`blue`) | outline | 192×96 |
| `research` | Research step | trapezoid | Blue | outline | 192×96 |
| `idea` | Pool of ideas or items | cloud | Blue | fill | 192×96 |
| `data` | Stored data, document, folder | cylinder | Yellow (`yellow`) | outline | 192×96 |
| `record` | Stored decision or log of a stop | cylinder | Red (`red`) | outline | 192×96 |
| `fanout` | Parallel items from one node (sources, copies) | rect | Indigo (`whimsy-blue`) | fill | 192×96 |
| `input` | Inputs that feed one node | rect | Mint (`green`) | fill | 192×96 |
| `output` | Final result: publish, post, send | rect | Mint (`green`) | fill | 192×96 |
| `review` | Review step | rect | Yellow | outline | 192×96 |
| `discard` | Ignore, dismiss, save for later | rect | Smoke | dashes | 192×96 |
| `stop` | Dropped or failed end | pill | Red | fill | 192×96 |
| `park` | Parked item | triangle | Orange (`orange`) | outline | 126×88 |

## Connector kinds

All connectors are elbow connectors with an arrow at the target.

| Kind | Colour | Line | Default label |
|---|---|---|---|
| `normal` | Gray (`silver`) | solid | none |
| `yes` | Mint (`green`) | solid | yes |
| `no` | Red (`red`) | solid | no |
| `join` | Mint | solid | none (fan-in to an output) |
| `stop` | Red, red text | solid | none |
| `revise` | Orange, orange text | solid | none |
| `loop` | Smoke (`light-gray`) | dashes | none (feedback to an earlier step) |

A labelled `normal` connector gets a white plate behind its label.

## Spacing

- Main path on one row, read left to right.
- 144 px between columns. 180 px before a node that two or more connectors join into.
- 146 px between rows of a fan-out stack (rows -1, 0, 1). Side branches (stored data, "no" paths)
  sit at row 2, 292 px below the main row.
- Shapes in one column share a centre line.

## Captions

Small (`s`) Slate text, centred above or below the node it describes. Use them for event names,
message text, URLs and IDs. Default width 264 px; widen to 312 px for long one-line names.
