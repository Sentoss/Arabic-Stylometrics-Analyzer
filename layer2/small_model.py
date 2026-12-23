"""The small copy of a trained tagger (layer 2a or 2b) for ordinary computers.

training/compress.py turns model.pt into two files beside config.json and tokenizer/:
  encoder.int8.onnx   the BERT encoder with 8-bit weights, run by onnxruntime
  heads.npz           the decision layers, in full precision
Both taggers use the small copy when their model folder holds these files and no
model.pt; nothing else about them changes.
"""
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

ENCODER, HEADS = "encoder.int8.onnx", "heads.npz"


def is_small(model_dir):
    d = Path(model_dir)
    return (d / ENCODER).exists() and not (d / "model.pt").exists()


class OnnxEncoder(torch.nn.Module):
    """Called like the transformers encoder it replaces."""

    def __init__(self, model_dir, hidden_size=768, threads=None):
        super().__init__()
        import onnxruntime as ort
        self.config = SimpleNamespace(hidden_size=hidden_size)
        o = ort.SessionOptions()
        o.intra_op_num_threads = threads or torch.get_num_threads()
        self.session = ort.InferenceSession(str(Path(model_dir) / ENCODER), o, providers=["CPUExecutionProvider"])

    def forward(self, input_ids, attention_mask):
        h = self.session.run(None, {"ids": input_ids.cpu().numpy(), "att": attention_mask.cpu().numpy()})[0]
        return SimpleNamespace(last_hidden_state=torch.from_numpy(h))


def heads(model_dir):
    """The decision layers' weights, named as in model.pt."""
    with np.load(Path(model_dir) / HEADS) as z:
        return {k: torch.from_numpy(z[k]) for k in z.files}
