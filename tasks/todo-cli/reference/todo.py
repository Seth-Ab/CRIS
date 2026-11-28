import argparse
import json
import sys
from pathlib import Path


def load(path):
    p = Path(path)
    if not p.exists():
        return {"next_id": 1, "items": []}
    data = json.loads(p.read_text())
    if isinstance(data, list):
        data = {"next_id": max([i["id"] for i in data], default=0) + 1, "items": data}
    return data


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2))


def main(argv=None, out=sys.stdout, err=sys.stderr) -> int:
    p = argparse.ArgumentParser(prog="todo")
    p.add_argument("--file", default="todo.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("add").add_argument("text")
    sub.add_parser("list").add_argument("--status", choices=["all", "open", "done"], default="all")
    sub.add_parser("done").add_argument("id", type=int)
    sub.add_parser("remove").add_argument("id", type=int)
    args = p.parse_args(argv)
    data = load(args.file)
    items = data["items"]
    if args.cmd == "add":
        items.append({"id": data["next_id"], "text": args.text, "done": False})
        data["next_id"] += 1
        save(args.file, data)
        print(f"added {items[-1]['id']}", file=out)
    elif args.cmd == "list":
        for it in items:
            if args.status == "all" or (args.status == "done") == it["done"]:
                print(f"{it['id']}. [{'x' if it['done'] else ' '}] {it['text']}", file=out)
    else:
        match = [it for it in items if it["id"] == args.id]
        if not match:
            print(f"error: no item {args.id}", file=err)
            return 1
        if args.cmd == "done":
            match[0]["done"] = True
            print(f"done {args.id}", file=out)
        else:
            items.remove(match[0])
            print(f"removed {args.id}", file=out)
        save(args.file, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
