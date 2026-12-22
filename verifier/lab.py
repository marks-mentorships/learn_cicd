"""cicd-lab: build the practice repo for one exercise, with your file in place, so you can run things by hand.

    uv run cicd-lab <exercise id> [--variant NAME]

The repo goes to playground/<exercise id>/ and is rebuilt from scratch each time. Edit the file in exercises/, not here.
"""

import argparse
import shutil
import sys

import yaml

from .repo import ROOT, build_repo


def main() -> None:
    parser = argparse.ArgumentParser(prog="cicd-lab", description=__doc__.split("\n\n")[0])
    parser.add_argument("id")
    parser.add_argument("--variant", help="also copy fixtures/variants/NAME into the repo")
    args = parser.parse_args()
    items = {i["id"]: i for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] for i in s["items"]}
    item = items.get(args.id)
    if not item or not item.get("repo_checks"):
        sys.exit(f"No exercise named {args.id!r}. Run `cicd-learn list` to see the ids.")
    if args.variant and not (ROOT / "fixtures" / "variants" / args.variant).is_dir():
        sys.exit(f"No variant named {args.variant!r}.")
    dest = ROOT / "playground" / item["id"]
    shutil.rmtree(dest, ignore_errors=True)
    dest.parent.mkdir(exist_ok=True)
    build_repo(item, dest, args.variant)
    print(f"Built playground/{item['id']}/ with your file at {item['repo_checks']['target']}")
    print(f"Next: cd playground/{item['id']}")


if __name__ == "__main__":
    main()
