"""Validate editorial entries and their task index without third-party dependencies."""
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

readme = Path("README.md").read_text(encoding="utf-8")
index = re.findall(r"^\| .*? \| \[([^\]]+)\]\(#([^)]+)\) \|$", readme, re.M)
sections = re.split(r"^## (.+)$", readme, flags=re.M)
headings = sections[1::2]
if not index or headings != ["Find a tool", *[name for name, _ in index], "Contributing", "License"]:
    raise SystemExit("The task index must match the directory headings in order.")

names, urls, anchors = set(), set(), set()
entry = re.compile(r"- \[([^\]]+)\]\((https://[^\s)]+)\) - (\S.*\.)")
for (category, anchor), body in zip(index, sections[4::2]):
    if anchor in anchors or anchor != category.lower().replace("&", "").replace(" ", "-"):
        raise SystemExit(f"Check the index link for {category}.")
    anchors.add(anchor)
    previous = ""
    for line in body.strip().split("\n"):
        match = entry.fullmatch(line)
        if not match:
            raise SystemExit(f"{category}: expected '- [Name](https://...) - Description.'")
        name, url, _ = match.groups()
        parsed = urlsplit(url)
        key = name.strip().casefold()
        link = (parsed.hostname, parsed.path.rstrip("/"), parsed.query)
        if not key or key in names or link in urls:
            raise SystemExit(f"{category}: missing or duplicate entry for {name}.")
        if key < previous:
            raise SystemExit(f"{category}: {name} is out of alphabetical order.")
        if not parsed.hostname or parsed.username is not None or any(
            p.startswith("utm_") or p in {"ref", "affiliate", "aff", "gclid", "fbclid"}
            for p in parse_qs(parsed.query.lower(), keep_blank_values=True)
        ):
            raise SystemExit(f"{name}: use a direct link without credentials or tracking.")
        names.add(key)
        urls.add(link)
        previous = key

print(f"Checked {len(names)} entries in {len(index)} categories.")
