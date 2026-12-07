"""Compares a build's report.json with the build that was tested in the game, for the person testing a new one.

  python ci_report.py <report.json> <notes.md>     writes what changed
  python ci_report.py <report.json> --update       makes this report the new baseline (after testing it)
"""
import json
import os
import re
import sys

BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "baseline.json")
LISTS = (("not_redirected", "Functions left as in the original game"),
         ("redirects", "Functions replaced by the mod"),
         ("own_writable", "Variables the mod keeps a private copy of"),
         ("initializers", "Initialisers"))


def names(report, key):
    # The compiler names anonymous namespaces after the source path, which differs between machines.
    return sorted({re.sub(r"\?A0x[0-9a-f]+", "?A0x", name) for name in report[key]})


def main():
    with open(sys.argv[1], encoding="utf-8") as handle:
        report = json.load(handle)
    if sys.argv[2] == "--update":
        with open(BASELINE, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({key: names(report, key) for key, _ in LISTS}, handle, indent=1)
            handle.write("\n")
        return
    with open(BASELINE, encoding="utf-8") as handle:
        baseline = json.load(handle)
    lines = ["## Compared with the tested build", ""]
    same = True
    for key, title in LISTS:
        now, before = names(report, key), baseline[key]
        added, removed = sorted(set(now) - set(before)), sorted(set(before) - set(now))
        lines.append(f"- {title}: {len(now)} (tested build: {len(before)})")
        for label, found in (("new", added), ("gone", removed)):
            same = same and not found
            lines += [f"  - {label}: `{name}`" for name in found[:20]]
            if len(found) > 20:
                lines.append(f"  - {label}: {len(found) - 20} more, see report.json in the run")
    lines += ["", "Same as the tested build." if same else
              "**Different from the tested build: check the features behind the names above.**"]
    text = "\n".join(lines) + "\n"
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(text)


if __name__ == "__main__":
    main()
