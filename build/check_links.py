# -*- coding: utf-8 -*-
import os
import re

root = r"E:\deepseek\web-final-project"
os.chdir(root)
htmls = sorted(f for f in os.listdir(".") if f.endswith(".html"))
missing, empty, external = [], [], []
for h in htmls:
    s = open(h, encoding="utf-8").read()
    for m in re.finditer(r'(?:src|href)\s*=\s*"([^"]*)"', s):
        u = m.group(1).strip()
        if u in ("", "#") or u.startswith("javascript:"):
            empty.append((h, u))
            continue
        if u.startswith(("http://", "https://", "mailto:", "tel:")):
            external.append((h, u))
            continue
        path = u.split("#")[0].split("?")[0]
        if path and not os.path.exists(path):
            missing.append((h, u))
print("HTML:", htmls)
print("missing:", missing if missing else "none")
print("empty:", empty if empty else "none")
print("external:", external)
