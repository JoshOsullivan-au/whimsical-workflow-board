# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Build Whimsical `edit` operations for a workflow board from a role-based spec.

Spec format (JSON):

    {
      "nodes": [
        {"id": "trg", "role": "start", "label": "Google Meet Ends", "col": 0, "row": 0},
        {"id": "dec", "role": "decision", "label": "Training event?", "col": 1, "row": 0, "width": 240}
      ],
      "edges": [
        {"from": "trg", "to": "dec"},
        {"from": "dec", "to": "top", "kind": "yes"},
        {"from": "top", "to": "fld", "label": "Topic"}
      ],
      "captions": [
        {"node": "trg", "side": "above", "text": "Event: \\"Weekly training\\"", "width": 312}
      ]
    }

Roles and edge kinds are listed in references/style-key.md. `width` is optional on nodes and
captions. A `\\n` in a label or caption forces a line break.

Output: {"operations": [...]} on stdout, ready for one Whimsical `edit` call. Problems go to stderr
and the exit code is 1.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

COL_GAP = 144
FAN_IN_EXTRA_GAP = 36
ROW_STEP = 146
CHAR_WIDTH_M = 8.0
CHAR_WIDTH_S = 6.5
LINE_HEIGHT_M = 24
CAPTION_LINE_HEIGHT = 20
CAPTION_GAP = 24
CAPTION_DEFAULT_WIDTH = 264
TEMP_ID_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]{0,63}$")
TOKEN_PATTERN = re.compile(
    r"`[^`]*`[\"'.,:;!?)]*|[\"'(]?(?:\[[^\]]*\]\s*\{[^}]*\}|\[[^\]]*\]|\{[^}]*\}|\([^)]*\))[\"'.,:;!?)]*|\S+"
)
MARKDOWN_LINE_START = re.compile(r"^(#{1,6}\s|[-*+]\s|\d+[.)]\s|>)")
JOINER_TOKENS = {"/", "+", "&", "-", "–", "→", "|"}
CODE_SPAN = re.compile(r"`[^`]*`")
EMPHASIS_UNDERSCORE = re.compile(r"(?<![\w])_[^_\s][^_]*_(?![\w])")


@dataclass(frozen=True)
class Role:
    """Visual definition of one node role."""

    shape_type: str
    color: str
    deco: str
    width: int
    height: int


@dataclass(frozen=True)
class ShapeText:
    """How much text fits inside a shape kind."""

    width_factor: float
    padding: int
    height_factor: float


ROLES: dict[str, Role] = {
    "start": Role("rect", "default", "fill", 192, 96),
    "step": Role("rect", "white", "outline", 192, 96),
    "optional": Role("rect", "white", "dashes", 192, 96),
    "decision": Role("diamond", "light-gray", "outline", 228, 158),
    "approval": Role("diamond", "green", "outline", 228, 158),
    "analysis": Role("parallelogram", "blue", "outline", 192, 96),
    "research": Role("trapezoid", "blue", "outline", 192, 96),
    "idea": Role("cloud", "blue", "fill", 192, 96),
    "brainstorm": Role("cloud", "blue", "outline", 192, 96),
    "data": Role("cylinder", "yellow", "outline", 192, 96),
    "record": Role("cylinder", "red", "outline", 192, 96),
    "fanout": Role("rect", "whimsy-blue", "fill", 192, 96),
    "input": Role("rect", "green", "fill", 192, 96),
    "output": Role("rect", "green", "fill", 192, 96),
    "status": Role("rect", "green", "dashes", 192, 96),
    "review": Role("rect", "yellow", "outline", 192, 96),
    "discard": Role("rect", "light-gray", "dashes", 192, 96),
    "stop": Role("pill", "red", "fill", 192, 96),
    "park": Role("triangle", "orange", "outline", 126, 88),
}

SHAPE_TEXT: dict[str, ShapeText] = {
    "rect": ShapeText(1.0, 24, 1.0),
    "cylinder": ShapeText(1.0, 24, 1.0),
    "parallelogram": ShapeText(0.67, 24, 1.0),
    "trapezoid": ShapeText(0.67, 24, 1.0),
    "diamond": ShapeText(0.44, 0, 0.5),
    "cloud": ShapeText(0.6, 0, 0.7),
    "pill": ShapeText(0.85, 24, 0.75),
    "triangle": ShapeText(0.5, 0, 0.5),
}

EDGE_KINDS: dict[str, dict[str, str]] = {
    "normal": {"color": "silver"},
    "yes": {"color": "green", "text": "yes"},
    "no": {"color": "red", "text": "no"},
    "join": {"color": "green"},
    "stop": {"color": "red", "text_color": "red"},
    "revise": {"color": "orange", "text_color": "orange"},
    "loop": {"color": "light-gray", "deco": "dashes"},
    "feedback": {"color": "green", "deco": "dashes"},
    "context": {"color": "silver", "deco": "dashes"},
}

SLANTED_SHAPES = {"parallelogram", "trapezoid"}


class SpecError(Exception):
    """Raised when the spec cannot produce a clean board."""


@dataclass
class Box:
    """A placed object on the board."""

    key: str
    x: int
    y: int
    width: int
    height: int

    def overlaps(self, other: Box) -> bool:
        """Return True when the two boxes share any area."""
        return (
            self.x < other.x + other.width
            and other.x < self.x + self.width
            and self.y < other.y + other.height
            and other.y < self.y + self.height
        )


@dataclass
class Node:
    """A spec node with its computed placement."""

    node_id: str
    role: Role
    label: str
    col: int
    row: float
    width: int
    height: int
    box: Box = field(init=False)


def tokenize(text: str) -> list[str]:
    """Split text into tokens that must stay on one line.

    Args:
        text: One paragraph of label text, without hard line breaks.

    Returns:
        Tokens in order. A code span such as `0 4 * * *`, a bracket group, a placeholder pair such
        as `[dd-mm-yy] {Topic}`, or a single word is one token. A lone joiner such as "/" or "+"
        stays with the word before it, so no line starts with it.
    """
    tokens: list[str] = []
    for token in TOKEN_PATTERN.findall(text):
        if token in JOINER_TOKENS and tokens:
            tokens[-1] = f"{tokens[-1]} {token}"
        else:
            tokens.append(token)
    return tokens


def markdown_problems(text: str) -> list[str]:
    """Find characters Whimsical would read as emphasis instead of showing them.

    A `*` outside a backtick code span disappears or turns text italic, and so does `_word_`.
    A backslash escape shows the backslash on the board, so backticks are the only safe fix.
    """
    plain = CODE_SPAN.sub("", text)
    problems = []
    if "*" in plain:
        problems.append("contains '*' outside backticks; wrap the value in backticks, for example `0 4 * * *`")
    if EMPHASIS_UNDERSCORE.search(plain):
        problems.append("contains _text_ that Whimsical shows as italics; wrap it in backticks")
    return problems


def greedy_wrap(tokens: list[str], max_chars: int) -> list[str]:
    """Fill lines with whole tokens, left to right, up to max_chars."""
    lines: list[str] = []
    current = ""
    for token in tokens:
        candidate = f"{current} {token}" if current else token
        if len(candidate) <= max_chars:
            current = candidate
        else:
            lines.append(current)
            current = token
    lines.append(current)
    return lines


def wrap_label(text: str, max_chars: int) -> list[str]:
    """Wrap a label into balanced lines without splitting any token.

    Each paragraph gets the fewest lines that fit, then the narrowest width that keeps that line
    count. That stops a single word from sitting alone on the last line.

    Args:
        text: Label text. `\\n` forces a line break.
        max_chars: Most characters allowed on one line.

    Returns:
        The wrapped lines.

    Raises:
        SpecError: If one token is longer than a line.
    """
    lines: list[str] = []
    for paragraph in text.split("\n"):
        tokens = tokenize(paragraph)
        if not tokens:
            lines.append("")
            continue
        longest = max(len(token) for token in tokens)
        if longest > max_chars:
            token = next(t for t in tokens if len(t) == longest)
            raise SpecError(f"token {token!r} has {longest} characters; the line holds {max_chars}")
        line_count = len(greedy_wrap(tokens, max_chars))
        width = next(w for w in range(longest, max_chars + 1) if len(greedy_wrap(tokens, w)) == line_count)
        lines.extend(greedy_wrap(tokens, width))
    return lines


def escape_markdown(line: str) -> str:
    """Stop Whimsical from reading a line start as a heading, list or quote."""
    return f"\\{line}" if MARKDOWN_LINE_START.match(line) else line


def shape_limits(shape_type: str, width: int, height: int) -> tuple[int, int]:
    """Return (characters per line, lines) that fit in a shape at font size m."""
    fit = SHAPE_TEXT[shape_type]
    max_chars = int((width * fit.width_factor - fit.padding) / CHAR_WIDTH_M)
    max_lines = max(1, int((height * fit.height_factor - 24) / LINE_HEIGHT_M))
    return max_chars, max_lines


def require(condition: bool, message: str, errors: list[str]) -> None:
    """Record a spec problem instead of stopping at the first one."""
    if not condition:
        errors.append(message)


def parse_nodes(spec: dict[str, Any], errors: list[str]) -> dict[str, Node]:
    """Validate the spec's nodes and return them by ID."""
    nodes: dict[str, Node] = {}
    for raw in spec.get("nodes", []):
        node_id = str(raw.get("id", ""))
        role_name = str(raw.get("role", ""))
        require(bool(TEMP_ID_PATTERN.match(node_id)), f"node id {node_id!r} is not a valid temp id", errors)
        require(node_id not in nodes, f"node id {node_id!r} is used twice", errors)
        require(role_name in ROLES, f"node {node_id!r}: unknown role {role_name!r}", errors)
        require("col" in raw and "row" in raw, f"node {node_id!r}: needs col and row", errors)
        if role_name not in ROLES or "col" not in raw or "row" not in raw:
            continue
        role = ROLES[role_name]
        nodes[node_id] = Node(
            node_id=node_id,
            role=role,
            label=str(raw.get("label", "")),
            col=int(raw["col"]),
            row=float(raw["row"]),
            width=int(raw.get("width", role.width)),
            height=int(raw.get("height", role.height)),
        )
    require(bool(nodes), "spec has no nodes", errors)
    return nodes


def place_nodes(nodes: dict[str, Node], edges: list[dict[str, Any]]) -> None:
    """Compute each node's box from its column and row."""
    columns = sorted({node.col for node in nodes.values()})
    col_width = {col: max(n.width for n in nodes.values() if n.col == col) for col in columns}
    fan_in_cols: set[int] = set()
    for node in nodes.values():
        sources = {e["from"] for e in edges if e.get("to") == node.node_id and e.get("from") in nodes}
        if sum(1 for s in sources if nodes[s].col < node.col) >= 2:
            fan_in_cols.add(node.col)
    col_x: dict[int, int] = {}
    cursor = 0
    for index, col in enumerate(columns):
        if index:
            previous = columns[index - 1]
            cursor += col_width[previous] + COL_GAP + (FAN_IN_EXTRA_GAP if col in fan_in_cols else 0)
        col_x[col] = cursor
    for node in nodes.values():
        centre_x = col_x[node.col] + col_width[node.col] / 2
        centre_y = node.row * ROW_STEP
        node.box = Box(
            node.node_id,
            round(centre_x - node.width / 2),
            round(centre_y - node.height / 2),
            node.width,
            node.height,
        )


def node_operation(node: Node, errors: list[str]) -> dict[str, Any]:
    """Build the add operation for one node, with checked line breaks."""
    max_chars, max_lines = shape_limits(node.role.shape_type, node.width, node.height)
    errors.extend(f"node {node.node_id!r}: {problem}" for problem in markdown_problems(node.label))
    try:
        lines = wrap_label(node.label, max_chars)
    except SpecError as error:
        errors.append(f"node {node.node_id!r}: {error}")
        lines = [node.label]
    if len(lines) > max_lines:
        errors.append(
            f"node {node.node_id!r}: label needs {len(lines)} lines, the shape holds {max_lines} "
            f"(shorten it, move detail to a caption, or set a larger width)"
        )
    return {
        "op": "add",
        "type": "shape",
        "temp_id": node.node_id,
        "shape_type": node.role.shape_type,
        "x": node.box.x,
        "y": node.box.y,
        "width": node.width,
        "height": node.height,
        "color": node.role.color,
        "deco": node.role.deco,
        "text": "\n".join(escape_markdown(line) for line in lines),
    }


def caption_operation(
    index: int, raw: dict[str, Any], nodes: dict[str, Node], errors: list[str]
) -> tuple[dict[str, Any], Box] | None:
    """Build a small text caption centred above or below its node."""
    target = nodes.get(str(raw.get("node", "")))
    side = str(raw.get("side", "below"))
    if target is None or side not in {"above", "below"}:
        errors.append(f"caption {index}: needs an existing node and side 'above' or 'below'")
        return None
    width = int(raw.get("width", CAPTION_DEFAULT_WIDTH))
    errors.extend(f"caption {index}: {problem}" for problem in markdown_problems(str(raw.get("text", ""))))
    try:
        lines = wrap_label(str(raw.get("text", "")), int(width / CHAR_WIDTH_S))
    except SpecError as error:
        errors.append(f"caption {index}: {error}")
        return None
    height = len(lines) * CAPTION_LINE_HEIGHT
    x = round(target.box.x + target.width / 2 - width / 2)
    y = target.box.y - CAPTION_GAP - height if side == "above" else target.box.y + target.height + CAPTION_GAP
    operation = {
        "op": "add",
        "type": "text",
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "color": "default",
        "font_size": "s",
        "text": "\n".join(escape_markdown(line) for line in lines),
    }
    return operation, Box(f"caption {index}", x, y, width, height)


def anchors(source: Node, target: Node) -> tuple[dict[str, float], dict[str, float]]:
    """Pick the connector sides from the relative position of two nodes."""
    if target.col > source.col:
        from_x = 0.875 if source.role.shape_type in SLANTED_SHAPES else 1.0
        to_x = 0.125 if target.role.shape_type in SLANTED_SHAPES else 0.0
        return {"rx": from_x, "ry": 0.5}, {"rx": to_x, "ry": 0.5}
    if target.col < source.col:
        return {"rx": 0.5, "ry": 0.0}, {"rx": 0.5, "ry": 0.0}
    if target.row > source.row:
        return {"rx": 0.5, "ry": 1.0}, {"rx": 0.5, "ry": 0.0}
    return {"rx": 0.5, "ry": 0.0}, {"rx": 0.5, "ry": 1.0}


def edge_operation(raw: dict[str, Any], nodes: dict[str, Node], errors: list[str]) -> dict[str, Any] | None:
    """Build the connector operation for one edge."""
    source = nodes.get(str(raw.get("from", "")))
    target = nodes.get(str(raw.get("to", "")))
    kind = str(raw.get("kind", "normal"))
    if source is None or target is None:
        errors.append(f"edge {raw.get('from')!r} -> {raw.get('to')!r}: unknown node")
        return None
    if kind not in EDGE_KINDS:
        errors.append(f"edge {source.node_id} -> {target.node_id}: unknown kind {kind!r}")
        return None
    style = EDGE_KINDS[kind]
    from_rel, to_rel = anchors(source, target)
    operation: dict[str, Any] = {
        "op": "add",
        "type": "conn",
        "from_id": source.node_id,
        "to_id": target.node_id,
        "connector_type": "elbow",
        "hops": "gap",
        "to_endpoint": "arrow",
        "from_rel": from_rel,
        "to_rel": to_rel,
        "color": style["color"],
    }
    if "deco" in style:
        operation["deco"] = style["deco"]
    if "text_color" in style:
        operation["text_color"] = style["text_color"]
    label = str(raw.get("label", style.get("text", "")))
    if label:
        operation["text"] = label
        if kind in {"normal", "loop", "feedback", "context"}:
            operation["bg_deco"] = "white"
    return operation


def build_operations(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Turn a spec into Whimsical edit operations.

    Args:
        spec: The parsed spec (see the module docstring).

    Returns:
        Shape operations, then caption operations, then connector operations.

    Raises:
        SpecError: With every problem found, one per line.
    """
    errors: list[str] = []
    nodes = parse_nodes(spec, errors)
    edges: list[dict[str, Any]] = list(spec.get("edges", []))
    if errors:
        raise SpecError("\n".join(errors))
    place_nodes(nodes, edges)
    operations = [node_operation(node, errors) for node in nodes.values()]
    boxes = [node.box for node in nodes.values()]
    for index, raw in enumerate(spec.get("captions", [])):
        built = caption_operation(index, raw, nodes, errors)
        if built:
            operations.append(built[0])
            boxes.append(built[1])
    for position, box in enumerate(boxes):
        for other in boxes[position + 1 :]:
            if box.overlaps(other):
                errors.append(f"{box.key} overlaps {other.key}: change a row, a column or a caption side")
    for raw in edges:
        built_edge = edge_operation(raw, nodes, errors)
        if built_edge:
            operations.append(built_edge)
    if errors:
        raise SpecError("\n".join(errors))
    return operations


def self_test() -> None:
    """Check the line-break rules against Josh's hand edits of 26/11/2026."""
    cases = {
        ("Create folder [dd-mm-yy] {Topic}", 21): ["Create folder", "[dd-mm-yy] {Topic}"],
        ("Post to Slack #ai-team-training", 21): ["Post to Slack", "#ai-team-training"],
        ("AI Team Training (Google Drive)", 21): ["AI Team Training", "(Google Drive)"],
        ("Extract topic (1-3 words)", 15): ["Extract topic", "(1-3 words)"],
        ('Folder "[dd-mm-yy] {Topic}" has', 20): ["Folder", '"[dd-mm-yy] {Topic}"', "has"],
        ("Line one\nLine two", 40): ["Line one", "Line two"],
        ('Event: "Weekly: all things tools, workflows, training"', 48): [
            'Event: "Weekly: all things',
            'tools, workflows, training"',
        ],
        ("Copy Meet Recording (MP4)", 21): ["Copy Meet", "Recording (MP4)"],
        ("Google Calendar / Meet Ends", 21): ["Google Calendar /", "Meet Ends"],
        ("Schedule `0 4 * * *` daily", 12): ["Schedule", "`0 4 * * *`", "daily"],
    }
    for (text, width), expected in cases.items():
        actual = wrap_label(text, width)
        assert actual == expected, f"{text!r}: expected {expected}, got {actual}"
    assert escape_markdown("#ai-team-training") == "#ai-team-training"
    assert escape_markdown("- item") == "\\- item"
    assert markdown_problems("Cron 0 4 * * *"), "a bare '*' must be reported"
    assert not markdown_problems("Cron `0 4 * * *` and thread_ts"), "code spans and snake_case are fine"
    assert markdown_problems("an _emphasis_ word"), "_text_ must be reported"
    assert shape_limits("diamond", 228, 158)[0] == 12, "diamond holds 12 characters"
    assert shape_limits("parallelogram", 192, 96)[0] == 13, "parallelogram holds 13 characters"
    try:
        wrap_label("#a-very-long-channel-name-here", 21)
    except SpecError:
        pass
    else:
        raise AssertionError("an over-long token must stop the build")
    print("self-test passed", file=sys.stderr)


def main() -> int:
    """Read a spec file and print the operations JSON."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", nargs="?", type=Path, help="path to the spec JSON")
    parser.add_argument("--self-test", action="store_true", help="run the line-break checks and exit")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.spec is None:
        parser.error("give a spec path or --self-test")
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    try:
        operations = build_operations(spec)
    except SpecError as error:
        print(f"spec problems:\n{error}", file=sys.stderr)
        return 1
    json.dump({"operations": operations}, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    shapes = sum(1 for op in operations if op["type"] == "shape")
    connectors = sum(1 for op in operations if op["type"] == "conn")
    print(f"{shapes} shapes, {connectors} connectors, {len(operations)} operations", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
