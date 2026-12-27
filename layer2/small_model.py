"""The small copy of a trained tagger (layer 2a or 2b) for ordinary computers.

training/compress.py turns model.pt into two files beside config.json and tokenizer/:
  encoder.int8.onnx   the BERT encoder with 8-bit weights, run by onnxruntime
  heads.npz           the decision layers, in full precision
Both taggers use the small copy when their model folder holds these files and no
model.pt. Everything here runs without PyTorch and transformers (numpy, scipy,
onnxruntime and tokenizers only), so the released program does not need them.
"""
import os
from pathlib import Path

import numpy as np

ENCODER, HEADS = "encoder.int8.onnx", "heads.npz"
N_SLOTS = 5


def is_small(model_dir):
    d = Path(model_dir)
    return (d / ENCODER).exists() and not (d / "model.pt").exists()


def threads():
    """Processor cores to use: OMP_NUM_THREADS if set, else all but one of the real ones."""
    n = os.environ.get("OMP_NUM_THREADS", "")
    return int(n) if n.isdigit() and int(n) else max(1, (os.cpu_count() or 2) // 2)


def log_softmax(x):
    m = x.max(-1, keepdims=True)
    return x - m - np.log(np.exp(x - m).sum(-1, keepdims=True))


def softmax(x):
    e = np.exp(x - x.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def gelu(x):
    from scipy.special import erf
    return (0.5 * x * (1 + erf(x / np.sqrt(2)))).astype(np.float32)


class Tokenizer:
    """tokenizer.json read directly; the few calls the taggers make of transformers' tokenizer."""

    def __init__(self, model_dir):
        from tokenizers import Tokenizer as T
        self.t = T.from_file(str(Path(model_dir) / "tokenizer" / "tokenizer.json"))
        self.t.no_truncation()
        self.t.no_padding()
        self.pad_token_id = self.t.token_to_id("[PAD]")

    def tokenize(self, word):
        return self.t.encode(word, add_special_tokens=False).tokens

    def encode(self, words, max_len):
        """(sub-token ids, the position of each word's first sub-token), cut at max_len."""
        self.t.enable_truncation(max_len)
        e = self.t.encode(words, is_pretokenized=True)
        self.t.no_truncation()
        wid = e.word_ids
        return e.ids, [i for i, w in enumerate(wid) if w is not None and (i == 0 or wid[i - 1] != w)]


class Encoder:
    def __init__(self, model_dir):
        self.path, self.n_threads = str(Path(model_dir) / ENCODER), None
        self.use_threads(threads())
        with np.load(Path(model_dir) / HEADS) as z:
            self.w = {k: z[k] for k in z.files}

    def use_threads(self, n):
        """Open the model for n processor cores."""
        if n == self.n_threads:
            return
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.intra_op_num_threads = n
        self.session, self.n_threads = ort.InferenceSession(self.path, o, providers=["CPUExecutionProvider"]), n

    def hidden(self, ids, att):
        return self.session.run(None, {"ids": np.asarray(ids, np.int64), "att": np.asarray(att, np.int64)})[0]

    def linear(self, name, x):
        return x @ self.w[name + ".weight"].T + self.w[name + ".bias"]


class SmallMorph(Encoder):
    """Layer 2a: log-probabilities of every feature's values for the given words."""

    def __init__(self, model_dir, n_heads):
        super().__init__(model_dir)
        self.n = n_heads

    def __call__(self, ids, first):
        x = self.hidden([ids], [[1] * len(ids)])[0][first]
        return [log_softmax(self.linear(f"heads.{k}", x)) for k in range(self.n)]


class SmallIrab(Encoder):
    """Layer 2b: probabilities for a padded batch (the layout of irab.py's torch model)."""

    def __init__(self, model_dir, clitics):
        super().__init__(model_dir)
        self.clitics = clitics

    def __call__(self, ids, att, first, wmask):
        hid = self.hidden(ids, att)
        x = np.take_along_axis(hid, first[:, :, None], 1)
        d, h = gelu(self.linear("dep.0", x)), gelu(self.linear("head.0", x))
        B, W = wmask.shape
        cand = np.concatenate([h, np.broadcast_to(self.w["slots"], (B,) + self.w["slots"].shape)], 1)
        arc = d @ self.w["bil"] @ cand.transpose(0, 2, 1)
        ok = np.concatenate([wmask, np.ones((B, N_SLOTS), bool)], 1)[:, None, :]
        arc = np.where(~ok | np.eye(W, W + N_SLOTS, dtype=bool)[None], -1e4, arc)
        out = {k: self.linear(k, x) for k in ("role", "func", "rel", "hidden")}
        out["target"] = arc
        for k in self.clitics:
            out[k] = self.linear("clitic." + k, x)
        return {k: softmax(v) for k, v in out.items()}
