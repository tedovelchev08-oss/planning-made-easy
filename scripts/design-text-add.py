"""Adds lines to the studio designs' dictionaries (public/designs/_shared/i18n/<lang>.js).

  python scripts/design-text-add.py <file.json>

The file maps an English line to its translations:
  {"section": "Amalfi", "lines": {"When": {"fr": "Quand", "de": "Wann", "es": "Cuándo", "it": "Quando"}}}
Lines already in a dictionary are left as they are. Then bump ?v= in luma-bridge.js (loadDict).
"""
import io, json, re, sys

LANGS = ["fr", "de", "es", "it"]
spec = json.load(io.open(sys.argv[1], encoding="utf-8"))
for lang in LANGS:
    path = "public/designs/_shared/i18n/%s.js" % lang
    src = io.open(path, encoding="utf-8").read()
    head, body = src.split("window.TWOFOLD_DESIGN_TEXT = {", 1)
    have = {json.loads(k) for k in re.findall(r'^\s*("(?:[^"\\]|\\.)*")\s*:', body, re.M)}
    add = [(k, v[lang]) for k, v in spec["lines"].items() if k not in have]
    if not add:
        continue
    entries = ",\n".join("  %s: %s" % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in add)
    inner = body.rsplit("};", 1)[0].rstrip()
    out = head + "window.TWOFOLD_DESIGN_TEXT = {" + inner + ",\n  // --- " + spec["section"] + " ---\n" + entries + "\n};\n"
    io.open(path, "w", encoding="utf-8", newline="\n").write(out)
    print(lang, "+", len(add))
