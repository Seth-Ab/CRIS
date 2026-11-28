import argparse
import json
import sys
from pathlib import Path


def load(path):
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else []


def save(path, items):
    Path(path).write_text(json.dumps(items, indent=2))


def main(argv=None, out=sys.stdout) -> int:
    p = argparse.ArgumentParser(prog="todo")
    p.add_argument("--file", default="todo.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("text")
    sub.add_parser("list")
    args = p.parse_args(argv)
    items = load(args.file)
    if args.cmd == "add":
        items.append({"id": len(items) + 1, "text": args.text, "done": False})
        save(args.file, items)
        print(f"added {items[-1]['id']}", file=out)
    elif args.cmd == "list":
        for it in items:
            print(f"{it['id']}. [{'x' if it['done'] else ' '}] {it['text']}", file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
