"""Layer 2a at analysis time: the fine-tuned CAMeLBERT-CA tagger as a disambiguator.

Drop-in replacement for camel-tools' BERTUnfactoredDisambiguator (same
`disambiguate(sentence)` → [DisambiguatedWord]). The tagger predicts a
probability for every value of 14 features; each dictionary reading (CAMeL
calima-msa-r13 + the Classical supplement) is scored by the geometric mean of
the probabilities of its own values, then divided by the best reading's score
(so the best reading scores 1, as in camel-tools).

usage:
  from layer2.disambiguator import ClassicalDisambiguator
  dis = ClassicalDisambiguator("/path/to/morph_model")
"""
import functools
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

MARK = re.compile("[ً-ْٰـ]")
import small_model  # noqa: E402
from stem_pattern import stem_pattern  # noqa: E402

FLOOR = 1e-4          # probability of a value the tagger never saw
DIAC_FREQ = Path(__file__).parent / "resources" / "diac_freq.tsv"


def encoder_config(model_dir, base):
    """The encoder's shape, kept beside the model. The base model's own weights are not
    needed (model.pt holds the trained ones), and their file is in an old format that
    newer transformers versions refuse to open; only the small config is fetched, once."""
    from transformers import AutoConfig
    here = Path(model_dir) / "encoder_config"
    if here.exists():
        return AutoConfig.from_pretrained(here)
    c = AutoConfig.from_pretrained(base)
    try:
        c.save_pretrained(here)
    except OSError:
        pass
    return c


class ClassicalDisambiguator:
    def __init__(self, model_dir, analyzer=None, device=None, max_len=256, top=1000):
        model_dir = Path(model_dir)
        if (model_dir / "morph_model").is_dir():
            model_dir = model_dir / "morph_model"
        cfg = json.load(open(model_dir / "config.json", encoding="utf-8"))
        self.feats = cfg["labels"]["features"]
        self.values = cfg["labels"]["values"]
        self.index = {f: {v: i for i, v in enumerate(self.values[f])} for f in self.feats}
        self.small = small_model.is_small(model_dir)
        if self.small:                       # no PyTorch needed
            self.tok = small_model.Tokenizer(model_dir)
            self.model = small_model.SmallMorph(model_dir, len(self.feats))
        else:
            import torch
            from transformers import AutoTokenizer
            from train_morph import Tagger
            self.tok = AutoTokenizer.from_pretrained(str(model_dir / "tokenizer"))
            self.model = Tagger(cfg["base"], [len(self.values[f]) for f in self.feats],
                                config=encoder_config(model_dir, cfg["base"]))
            state = torch.load(model_dir / "model.pt", map_location="cpu")
            self.model.load_state_dict(state.get("model", state) if isinstance(state, dict) else state)
            self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
            self.model.to(self.device).eval()
        self.max_len, self.top = max_len, top
        if analyzer is None:
            from camel_tools.morphology.database import MorphologyDB
            from camel_tools.morphology.analyzer import Analyzer
            analyzer = Analyzer(MorphologyDB.builtin_db("calima-msa-r13", "a"),
                                backoff="ADD_PROP", cache_size=100000)
        self._analyzer = analyzer          # same attribute name as camel-tools (Restorer swaps it)
        # exact ties (same features, different vowels: حَدَّثَنا / حَدَثَنا) go to
        # the form Classical text writes more often
        from diac_freq import key
        self._key = functools.lru_cache(50000)(key)          # the same forms come again and again
        self.freq = {}
        if DIAC_FREQ.exists():
            for line in open(DIAC_FREQ, encoding="utf-8"):
                k, n = line.rstrip("\n").split("\t")
                self.freq[k] = int(n)

    # -- the tagger --------------------------------------------------------
    def _pieces(self, words):
        """Split a long sentence so that each piece fits in max_len sub-tokens."""
        out, cur, n = [], [], 2
        for w in words:
            k = max(1, len(self.tok.tokenize(w)))
            if cur and n + k > self.max_len:
                out.append(cur)
                cur, n = [], 2
            cur.append(w)
            n += k
        if cur:
            out.append(cur)
        return out

    def _log_probs(self, piece):
        """One array (words × values) of log-probabilities per feature."""
        if self.small:
            return self.model(*self.tok.encode(piece, self.max_len))
        import torch
        enc = self.tok(piece, is_split_into_words=True, truncation=True,
                       max_length=self.max_len, return_tensors="pt")
        wid = enc.word_ids()
        first = [i for i, w in enumerate(wid) if w is not None and (i == 0 or wid[i - 1] != w)]
        with torch.no_grad():
            logits = self.model(enc["input_ids"].to(self.device), enc["attention_mask"].to(self.device),
                                torch.tensor([[0, i] for i in first]).to(self.device))
        return [lg.log_softmax(-1).cpu().numpy() for lg in logits]

    def predict(self, words):
        """Per word: {feature: log-probability vector}."""
        res = []
        for piece in self._pieces([MARK.sub("", w) or w for w in words]):
            lps = self._log_probs(piece)
            res += [{f: lps[k][j] for k, f in enumerate(self.feats)} for j in range(len(lps[0]))]
        return res

    # features left out when choosing a reading: set to ("cas", "mod") when case and
    # mood come from layer 2b (design decision), so a name with no case ending
    # (CAMeL writes names caseless) is not out-scored by a common noun with one
    ignore = ()

    def pattern_of(self, analysis):
        """The reading's stem pattern in the pattern head's classes (morph_v8 on). Not
        CAMeL's own `pattern` field, which is the whole word with its affixes."""
        p = stem_pattern(analysis.get("stem"), analysis.get("root"))
        return p if p in self.index["pattern"] else "other"

    def score(self, analysis, lp):
        s, n = 0.0, 0
        for f in self.feats:
            if f in self.ignore:
                continue
            v = self.pattern_of(analysis) if f == "pattern" else analysis.get(f)
            i = self.index[f].get(v)
            s += float(lp[f][i]) if i is not None else math.log(FLOOR)
            n += 1
        return math.exp(s / n)

    # readings that agree on every feature but the pattern (حِين / حَيْن, دِين / دَيْن): the
    # pattern head cannot always tell them apart (with a tie in training, e.g. حِينَ noun /
    # preposition, it learns «-» and leaves the two nouns to chance), so a decisive
    # Classical frequency settles them, as in layer 1: the vowelled form seen ≥ PRIOR_MIN
    # times in Tashkeela and ≥ PRIOR_RATIO times as often as the other one.
    PRIOR_MIN, PRIOR_RATIO = 5, 5

    def frequency_prior(self, scored, lp):
        # only where the pattern head has no opinion on these readings: its most likely
        # pattern is none of theirs (حين: «-»). Where it has one (تُسْقِط / تَسْقُط, البِناء /
        # البَنّاء) the model decides, as before.
        if "pattern" not in self.feats:
            return scored
        v = lp["pattern"]
        top_pattern = self.values["pattern"][int(v.argmax())]
        skip = set(self.ignore) | {"pattern"}
        groups = {}
        for k, (s, a) in enumerate(scored):
            g = tuple(a.get(f) for f in self.feats if f not in skip)
            groups.setdefault(g, []).append(k)
        out = list(scored)
        for ks in groups.values():
            forms = {}
            for k in ks:
                forms.setdefault(self._key(scored[k][1].get("diac") or ""), []).append(k)
            if len(forms) < 2 or top_pattern in {self.pattern_of(scored[k][1]) for k in ks}:
                continue
            ranked = sorted(forms, key=lambda f: -self.freq.get(f, 0))
            top, second = self.freq.get(ranked[0], 0), self.freq.get(ranked[1], 0)
            if top < self.PRIOR_MIN or top < self.PRIOR_RATIO * max(second, 1):
                continue
            best = max(scored[k][0] for k in ks)
            for k in forms[ranked[0]]:
                out[k] = (max(scored[k][0], best), scored[k][1])
        return out

    def top_features(self, lp):
        """{feature: most likely value} for one word's prediction."""
        out = {}
        for f in self.feats:
            v = lp[f]
            i = int(v.argmax())
            out[f] = self.values[f][i]
        return out

    # -- camel-tools interface ----------------------------------------------
    def disambiguate(self, sentence):
        from camel_tools.disambig.common import DisambiguatedWord, ScoredAnalysis
        preds = self.predict(sentence)
        # the model's own reading of each word, from context alone (no dictionary):
        # used for words the dictionary has no reading for (restorer: status oov)
        self.last_predictions = [self.top_features(lp) for lp in preds]
        # how sure the model is, from context, that each word is a verb (layer 2b's verb rule)
        v = self.values["pos"].index("verb")
        self.last_verb_p = [float(np.exp(lp["pos"][v])) for lp in preds]
        out = []
        for word, lp in zip(sentence, preds):
            analyses = self._analyzer.analyze(word)
            if not analyses:
                out.append(DisambiguatedWord(word, []))
                continue
            scored = [(self.score(a, lp), a) for a in analyses]
            scored = self.frequency_prior(scored, lp)
            best = max(s for s, _ in scored) or 1.0
            sa = [ScoredAnalysis(s / best, a, a.get("diac", ""), a.get("pos_lex_logprob", -99),
                                 a.get("lex_logprob", -99)) for s, a in scored]
            f = lambda x: self.freq.get(self._key(x.diac or ""), 0)
            sa.sort(key=lambda x: (-round(x.score, 6), -f(x), -x.pos_lex_logprob, -x.lex_logprob))
            out.append(DisambiguatedWord(word, sa[:self.top]))
        return out
