"""Count Markdown characters and check for a net reduction across a skill."""

import argparse
from pathlib import Path


def count(path):
    text = path.read_text(encoding="utf-8")
    return len(text), sum(not char.isspace() for char in text)


def measure(root):
    entry = root / "SKILL.md"
    if entry.is_symlink() or not entry.is_file():
        raise ValueError(f"Expected a regular file at {entry}")
    main, content = count(entry)
    total = main
    for path in root.rglob("*"):
        if path == entry or path.suffix.lower() not in {".md", ".markdown"}:
            continue
        if path.is_symlink() or not path.is_file():
            continue
        length, nonspace = count(path)
        total += length
        content += nonspace
    return main, total, content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Directory containing SKILL.md")
    parser.add_argument("--before", nargs=2, type=int, metavar=("TOTAL", "NONSPACE"))
    args = parser.parse_args()
    try:
        entry, total, content = measure(args.root)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"SKILL.md={entry} total={total} nonspace={content}")
    if args.before is None:
        return 0
    old_total, old_content = args.before
    print(f"removed={old_total - total} nonspace_removed={old_content - content}")
    if total >= old_total or content >= old_content:
        print("No net reduction in both counts. Review the remaining text.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
