#!/usr/bin/env python3
"""Pre-push test: internal links exist, no Gumroad link on paid-product pages, Stripe link on each paid page."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "_src"))
from stripe_links import STRIPE_LINKS
errs = []
pages = list(root.rglob("index.html"))
for f in pages:
    t = f.read_text(encoding="utf-8")
    for h in re.findall(r'href="(/[^"#?]*)', t):
        p = root / h.lstrip("/")
        if not (p.is_file() or (p / "index.html").is_file()):
            errs.append(f"{f.relative_to(root)}: broken link {h}")
    rel = f.parent.name
    if rel in STRIPE_LINKS:
        if "vibetoolsai.gumroad.com" in t.replace("terms", ""):
            errs.append(f"{rel}: Gumroad link on paid page")
        if STRIPE_LINKS[rel] not in t:
            errs.append(f"{rel}: Stripe link missing")
print(f"{len(pages)} pages checked, {len(errs)} problems")
print("\n".join(errs[:30]))
sys.exit(1 if errs else 0)
