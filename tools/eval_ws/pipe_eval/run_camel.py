"""CAMeL's original MSA disambiguator on the same 400 held-out passages as new.jsonl."""
import json, re, sys
from camel_tools.disambig.bert import BERTUnfactoredDisambiguator
d = BERTUnfactoredDisambiguator.pretrained("msa", top=1, use_gpu=False)
V = re.compile("[ً-ْٰـ]")
with open("camel.jsonl", "w") as f:
    for k, l in enumerate(open("new.jsonl")):
        r = json.loads(l)
        plain = [V.sub("", w) for w in r["gold"]]
        res = d.disambiguate(plain)
        pred = [(x.analyses[0].analysis.get("diac") if x.analyses and x.analyses[0].analysis.get("source") != "backoff" else w)
                for x, w in zip(res, plain)]
        f.write(json.dumps({"id": r["id"], "gold": r["gold"], "pred": pred}, ensure_ascii=False) + "\n")
        if k % 100 == 0: print(k, flush=True)
