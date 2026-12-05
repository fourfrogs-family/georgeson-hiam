#!/usr/bin/env python3
"""Check the split rules docs after a merge (rules keeper).

Usage: python3 rules_check.py RULES_DIR [REPO_DIR]

RULES_DIR holds the rules docs (rules-*.md; the frozen archive and the
site-design pointer are skipped). REPO_DIR, if given, is a checkout of the
site repo, used to check that every `tools/...` path the rules name exists.

Checks, printed as FAIL lines (exit 1 if any):
  1. A rule line that appears in more than one doc, or twice in one doc.
  2. A numbered list (image rules) whose numbers skip or repeat.
  3. A `tools/...` path named in the rules that isn't in the repo.
  4. A rule that still points at a project copy (`claude/tools-...`) of a
     script that now exists in the repo's tools/ folder.
"""
import collections, os, re, sys

SKIP = {"rules-archive-full-3dec.md", "rules-site-design.md"}


def rule_lines(text):
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("- ") or re.match(r"^\d+\. ", s):
            yield s


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    rdir = sys.argv[1]
    repo = sys.argv[2] if len(sys.argv) > 2 else None
    docs = sorted(f for f in os.listdir(rdir)
                  if f.startswith("rules-") and f.endswith(".md")
                  and f not in SKIP and not f.startswith("rules-proposed-")
                  and not f.startswith("rules-keeper-"))
    fails = []
    seen = collections.defaultdict(list)
    for d in docs:
        text = open(os.path.join(rdir, d), encoding="utf-8").read()
        for s in rule_lines(text):
            seen[s].append(d)
        nums = [int(m.group(1)) for m in re.finditer(r"^(\d+)\. ", text, re.M)]
        if nums and nums != list(range(1, len(nums) + 1)):
            fails.append(f"{d}: numbered rules skip or repeat ({nums[:3]}...)")
        if repo:
            for p in sorted(set(re.findall(r"`(tools/[^`\s]+)`", text))):
                if not os.path.exists(os.path.join(repo, p)):
                    fails.append(f"{d}: names {p}, not in the repo")
            for m in sorted(set(re.findall(r"`claude/tools-([^`\s]+)`", text))):
                for root, _, files in os.walk(os.path.join(repo, "tools")):
                    if m in files or m.replace("-", "/") in files:
                        fails.append(f"{d}: points at claude/tools-{m}; the repo has it in {os.path.relpath(root, repo)}/")
                        break
                else:
                    stem = m.replace("standin-picker-", "")
                    hit = [os.path.join(r, f) for r, _, fs in os.walk(os.path.join(repo, "tools")) for f in fs if f == stem]
                    if hit:
                        fails.append(f"{d}: points at claude/tools-{m}; the repo has {os.path.relpath(hit[0], repo)}")
    for s, where in seen.items():
        if len(where) > 1 and "Merged into rule" not in s:
            fails.append(f"in {', '.join(where)}: {s[:90]}")
    for f in fails:
        print("FAIL", f)
    print(f"{len(docs)} docs, {sum(len(v) for v in seen.values())} rule lines, {len(fails)} problems")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
