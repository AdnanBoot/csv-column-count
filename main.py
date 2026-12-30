"""Count CSV fields per line, following the brief's scanner to the letter.

Reads the single input file from MAKEFUN_INPUT_DIR (or /input) and writes
one decimal field count per input line to MAKEFUN_OUTPUT_DIR (or /output),
same <id>.out name.

Scanner rules (from the competition brief):
- A line ends at LF and nowhere else: split on b'\\n' only. Python's
  str.splitlines() would also split on VT/FF/U+0085/U+2028/U+2029, so the
  input is handled as raw bytes throughout.
- A double-quote toggles the in-quotes flag, EXCEPT a doubled double-quote
  while inside quotes, which consumes both and leaves the flag on. A comma
  while the flag is off ends the current field.
- A doubled quote has the same net effect on the flag as two plain toggles
  (off then on again) with nothing between them, so for counting commas the
  naive toggle model agrees with the scanner on every line. Splitting the
  line at every double-quote therefore alternates outside/inside pieces
  starting outside, and the field count is 1 + the commas in the
  even-indexed pieces. This is one of the two methods the rules verify
  against the generator on every line.
- An empty line has one field; a trailing comma still ends a field.
- Only U+002C (comma) and U+0022 (double-quote) mean anything. Backslash,
  single quotes, other scripts' commas/quotes, BOM, NUL and control
  characters are ordinary bytes here.

Performance: the whole scan is C-level work (bytes.split / bytes.count);
the only Python loop is over the pieces of one line, and it lives inside a
function (a top-level loop is 2-3.5x slower in CPython). No recursion, so
the 70,000-quote lines cannot blow the stack.
"""

import os
import sys

COMMA = b","
QUOTE = b'"'
LF = b"\n"


def count_fields(line):
    """Field count of one line (bytes, without its LF)."""
    parts = line.split(QUOTE)
    total = 1
    # Even-indexed pieces are outside quotes; odd ones inside.
    # Joining the even pieces and counting once keeps the heavy work in C.
    total += b"".join(parts[::2]).count(COMMA)
    return total


def run():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    if not names:
        return 1
    in_name = names[0]
    in_path = os.path.join(in_dir, in_name)
    stem = in_name[:-3] if in_name.endswith(".in") else in_name
    out_path = os.path.join(out_dir, stem + ".out")

    with open(in_path, "rb") as f:
        data = f.read()

    lines = data.split(LF)
    # The file ends with one trailing LF, which ends the last line; it
    # starts no further line. Drop the empty piece split() leaves behind.
    if data.endswith(LF):
        lines.pop()

    out_lines = [str(count_fields(line)) for line in lines]

    with open(out_path, "wb") as f:
        if out_lines:
            f.write(("\n".join(out_lines) + "\n").encode("ascii"))
    return 0


if __name__ == "__main__":
    sys.exit(run())
