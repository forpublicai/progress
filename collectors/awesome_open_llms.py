#!/usr/bin/env python3
"""Parse rioyokotalab/awesome-open-llms README tables into snapshots/awesome_open_llms.json.

  python3 collectors/awesome_open_llms.py README.md snapshots/awesome_open_llms.json <commit>
"""
import json, re, sys
src, out, commit = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(src, encoding="utf-8").read()
def clean(s):
    s = re.sub(r"\*\*|`", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.replace("&amp;", "&").replace("unverified", "(unverified)")
    return re.sub(r"\s+", " ", s).strip()
rows, region = [], None
for line in text.splitlines():
    if line.startswith("## "):
        region = line[3:].strip()
    if not line.startswith("| **"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    m = re.match(r"\*\*\[([^\]]+)\]\(([^)]+)\)\*\*\s*(?:—\s*(.*))?", cells[0])
    if m:
        name, url, host = m.group(1), m.group(2), clean(m.group(3) or "")
    else:
        m = re.match(r"\*\*([^*]+)\*\*\s*(?:—\s*(.*))?", cells[0])
        name, url, host = m.group(1).strip(), None, clean(m.group(2) or "")
    if region.startswith("The machines"):
        rows.append({"region": region, "kind": "machine", "name": name, "host": host, "accelerators": clean(cells[1]),
                     "rmax_rank": clean(cells[2]), "funding": clean(cells[3]), "models": clean(cells[4])})
    else:
        oc = cells[2]; om = re.match(r"`([^`]+)`\s*(.*)", oc)
        rows.append({"region": region, "kind": "programme", "name": name, "url": url, "host": host,
                     "latest_release": clean(cells[1]), "openness": om.group(1) if om else None,
                     "licence": clean(om.group(2)) if om else clean(oc), "compute": clean(cells[3]), "funding": clean(cells[4])})
doc = {"about": "Every row of Rio Yokota's awesome-open-llms survey of open model programmes, parsed from its README. CC0. Figures as the list states them, as of 19 Oct 2026; '(unverified)' is the list's own flag. Refresh by re-running the parser on a newer commit.",
       "source": "https://github.com/rioyokotalab/awesome-open-llms", "commit": commit, "as_of": "2026-10-19", "license": "CC0-1.0", "rows": rows}
json.dump(doc, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False); open(out, "a").write("\n")
print(len(rows), sum(r["kind"] == "machine" for r in rows))
