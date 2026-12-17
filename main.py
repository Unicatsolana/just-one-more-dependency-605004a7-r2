import os
import tempfile

ENTRY = (
    "Just one more dependency, please: I hallucinated its name into the "
    "code three times, so now someone has to publish it before a stranger "
    "squats it."
)


def validate_line(line):
    # Kit gate: /output/entry.txt is UTF-8 text, 1-200 characters,
    # one line, not only whitespace.
    if not isinstance(line, str):
        raise ValueError("entry must be text")
    if not 1 <= len(line) <= 200:
        raise ValueError(f"entry must be 1-200 characters, got {len(line)}")
    if any(sep in line for sep in ("\n", "\r", "\v", "\f", "\x85", "\u2028", "\u2029")):
        raise ValueError("entry must be a single line")
    if line != line.strip() or not line.strip():
        raise ValueError("entry must not be blank or padded")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("entry must not contain control characters")
    line.encode("utf-8")
    return line


def write_entry_atomic(out_dir, line):
    """Write entry.txt atomically: temp file in the same directory, then rename.

    A crash or interrupted run can never leave a half-written entry.txt
    behind for the grader; readers see either the old file or the new one.
    """
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return path


def verify_written(path, line):
    """Read the entry back and require an exact byte-for-byte match.

    The gate grades the file, not this process, so a truncated or
    newline-mangled write must fail loudly here instead of silently
    submitting a different line than the one that was validated.
    """
    with open(path, "rb") as f:
        raw = f.read()
    if raw != line.encode("utf-8"):
        raise ValueError(f"written entry does not match validated line: {raw!r}")
    validate_line(raw.decode("utf-8"))
    return len(raw)


def main():
    validate_line(ENTRY)
    local_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    try:
        path = write_entry_atomic("/output", ENTRY)
    except OSError:
        path = write_entry_atomic(local_dir, ENTRY)
    byte_count = verify_written(path, ENTRY)
    print(path)
    print(ENTRY)
    print(len(ENTRY))
    print(byte_count)


if __name__ == "__main__":
    main()
