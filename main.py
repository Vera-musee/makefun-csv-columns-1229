"""Count CSV fields per line with a quote-aware scanner.

Reads the single *.in file in INPUT_DIR (default /input) and writes one
field count per line to the matching .out file in OUTPUT_DIR (default
/output). Lines are split on LF only; nothing is stripped or trimmed.
"""

import glob
import os
import re

# One quoted section, exactly as the scanner walks it: an opening quote
# anywhere, then plain characters and doubled quotes ("", the in-quotes
# escape) consumed possessively so a "" pair is never reinterpreted as
# close-plus-open, then a closing quote -- or end of line, since an
# unclosed quote stays open only to the end of its line. The section
# never spans a newline, so stripping sections keeps every LF in place
# and removes precisely the commas the scanner would ignore.
QUOTED = re.compile(rb'"(?:[^"\n]++|"")*+(?:"|(?=\n)|\Z)')


def count_all(data: bytes) -> bytes:
    """One field count per line: commas outside quotes, plus one."""
    if not data:
        return b""
    ends_with_lf = data.endswith(b"\n")
    if b'"' in data:
        data = QUOTED.sub(b"", data)
    lines = data.split(b"\n")
    if ends_with_lf:
        # The LF terminates the last line; no extra empty line after it.
        lines.pop()
    return b"".join(str(line.count(b",") + 1).encode("ascii") + b"\n" for line in lines)


def main() -> None:
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    inputs = sorted(glob.glob(os.path.join(in_dir, "*.in")))
    if len(inputs) != 1:
        raise SystemExit(f"expected exactly one .in file in {in_dir}, found {len(inputs)}")
    src = inputs[0]
    with open(src, "rb") as f:
        data = f.read()

    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(src))[0]
    out_path = os.path.join(out_dir, stem + ".out")
    with open(out_path, "wb") as f:
        f.write(count_all(data))


if __name__ == "__main__":
    main()
