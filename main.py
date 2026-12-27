"""Balanced-bracket checker for the make.fun bounty entry.

Reads the single ``<id>.in`` file from ``/input`` as raw UTF-8 bytes,
keeps only the six ASCII bracket bytes and line feeds at C speed, then
checks each line independently with an iterative stack. Writes
``/output/<id>.out`` with one lowercase ``true``/``false`` per line.
"""

import glob
import os
import sys

BRACKETS = b"()[]{}"
OPENERS = frozenset(b"([{")
CLOSERS = frozenset(b")]}")
MATCH = {40: 41, 41: 40, 91: 93, 93: 91, 123: 125, 125: 123}
IS_CLOSER = {41, 93, 125}

# Delete every byte that is not a bracket or a newline.
# UTF-8 multibyte bytes are all >= 128, so they can never alias an
# ASCII bracket and are safely removed here.
_KEEP = BRACKETS + b"\n"
_DELETE = bytes(b for b in range(256) if b not in _KEEP)


def extract_brackets(data: bytes) -> list[bytes]:
    """Return one bytes object per line containing only bracket bytes.

    Splits on LF and drops only the final empty piece left by the
    trailing LF. A file of exactly one LF yields one empty line; a
    truly empty file yields no lines.
    """
    cleaned = data.translate(None, _DELETE)
    parts = cleaned.split(b"\n")
    if parts and parts[-1] == b"":
        parts.pop()
    return parts


def balanced(line: bytes) -> bool:
    """True iff the brackets on one line nest properly."""
    _match = MATCH
    _is_closer = IS_CLOSER
    stack: list[int] = []
    push = stack.append
    pop = stack.pop
    for b in line:
        if b in OPENERS:
            push(b)
        elif b in _is_closer:
            if not stack or _match[stack[-1]] != b:
                return False
            pop()
    return not stack


def main() -> None:
    inputs = glob.glob("/input/*.in")
    if len(inputs) != 1:
        sys.stderr.write("expected exactly one /input/<id>.in file\n")
        sys.exit(1)

    in_path = inputs[0]
    ident = os.path.splitext(os.path.basename(in_path))[0]

    with open(in_path, "rb") as fh:
        data = fh.read()

    lines = extract_brackets(data)
    out_lines = ["true" if balanced(line) else "false" for line in lines]
    out_data = ("\n".join(out_lines) + "\n").encode("ascii") if out_lines else b""

    os.makedirs("/output", exist_ok=True)
    with open(f"/output/{ident}.out", "wb") as fh:
        fh.write(out_data)


if __name__ == "__main__":
    main()
