"""Build the page: page/template.html + labels.json -> docs/index.html (SCRIPT_URL filled in)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
url = sys.argv[1] if len(sys.argv) > 1 else "__SCRIPT_URL__"
out = sys.argv[2] if len(sys.argv) > 2 else "dist/index.html"
t = open(os.path.join(HERE, "page/template.html"), encoding="utf-8").read()
L = json.load(open(os.path.join(HERE, "labels.json"), encoding="utf-8"))
t = t.replace("__LABELS__", json.dumps(L, ensure_ascii=False)).replace("'__SCRIPT_URL__'", json.dumps(url))
import os; os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(t)
print("wrote", out)
