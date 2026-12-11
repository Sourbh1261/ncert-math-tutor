"""List every table row whose numbers differ between two analysis markdown files. usage: python compare_analyses.py old.md new.md out.md"""
import re, sys
def rows(p):
    d = {}
    for l in open(p, encoding="utf-8"):
        if l.startswith("|") and not l.startswith("|---"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            d.setdefault(c[0], []).append(c[1:])
    return d
a, b = rows(sys.argv[1]), rows(sys.argv[2]); out = [f"# Numbers that moved: {sys.argv[1]} -> {sys.argv[2]}", "", "| row | old | new |", "|---|---|---|"]; n = 0
for k in b:
    if k in a and a[k] != b[k]:
        for x, y in zip(a[k], b[k]):
            if x != y: out.append(f"| {k[:150]} | {' ; '.join(x)} | {' ; '.join(y)} |"); n += 1
    elif k not in a: out.append(f"| NEW ROW {k[:150]} | | {' ; '.join(b[k][0])} |"); n += 1
out.append(f"\n{n} rows differ."); open(sys.argv[3], "w", encoding="utf-8").write("\n".join(out)); print(n, "rows differ")
