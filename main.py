"""Write the funniest one-line 3 A.M. text from a cat to /output/entry.txt.

The competition gate requires UTF-8 text of 1 to 120 characters, exactly
one line, and not only whitespace. This program validates its own line
against those rules before writing it, and falls back to a local
``output/`` directory when ``/output`` is not writable (local runs).
"""

import os
import sys

# The grader runs ``python3 -P -s /bot/main.py``, which leaves this
# file's folder off sys.path; add it back so sibling modules would work.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LINE = (
    "update: I caught the moth, ate it, threw up in your left shoe, "
    "and now I'm starving — anyway, u up?"
)

MAX_CHARS = 120


def validate(line: str) -> str:
    """Return the line if it passes the gate, else raise ValueError."""
    if not isinstance(line, str):
        raise ValueError("entry must be text")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if not line.strip():
        raise ValueError("entry must not be empty or only whitespace")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("entry must not contain control characters")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry must be 1 to {MAX_CHARS} characters, got {len(line)}"
        )
    line.encode("utf-8")  # raises if it cannot be written as UTF-8
    return line


def output_path() -> str:
    """Prefer /output/entry.txt; fall back to ./output/entry.txt locally."""
    try:
        os.makedirs("/output", exist_ok=True)
        probe = os.path.join("/output", ".write-probe")
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("ok")
        os.remove(probe)
        return "/output/entry.txt"
    except OSError:
        local_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(local_dir, exist_ok=True)
        return os.path.join(local_dir, "entry.txt")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args not in ([], ["--check"]):
        print("usage: main.py [--check]", file=sys.stderr)
        return 2
    line = validate(LINE)
    if args == ["--check"]:
        # Dry-run gate check: validate and report without touching output.
        print(f"ok: {len(line)} characters, one line: {line}")
        return 0
    path = output_path()
    # Write with no trailing newline so the file holds exactly one line.
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    # The collector reads outputs as another user: keep them world-readable.
    try:
        os.chmod(os.path.dirname(path), 0o755)
        os.chmod(path, 0o644)
    except OSError:
        pass
    print(f"wrote {len(line)} characters to {path}: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
