"""Make the small copy of a trained tagger (layer 2a morph_vN or layer 2b irab_vN).

The BERT encoder goes to ONNX with 8-bit weights (encoder.int8.onnx, a quarter of the
size); the decision layers stay in full precision (heads.npz). layer2/small_model.py runs it.

usage: python training/compress.py MODEL_DIR ENCODER_CONFIG_DIR OUT_DIR
"""
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import torch
from transformers import AutoConfig, AutoModel


class Enc(torch.nn.Module):
    def __init__(self, m):
        super().__init__()
        self.m = m

    def forward(self, ids, att):
        return self.m(input_ids=ids, attention_mask=att).last_hidden_state


def main(src, cfgp, out):
    src, out = Path(src), Path(out); out.mkdir(parents=True, exist_ok=True)
    cfg = AutoConfig.from_pretrained(cfgp); cfg._attn_implementation = "eager"
    st = torch.load(src / "model.pt", map_location="cpu", weights_only=True)
    st = st.get("model", st)
    enc = AutoModel.from_config(cfg, add_pooling_layer=False)
    miss, unexp = enc.load_state_dict({k[4:]: v for k, v in st.items() if k.startswith("enc.")}, strict=False)
    assert not miss, miss
    assert all("pooler" in k or "position_ids" in k for k in unexp), unexp
    np.savez(out / "heads.npz", **{k: v.numpy() for k, v in st.items() if not k.startswith("enc.")})
    enc.eval(); ids = torch.randint(5, 1000, (2, 12)); att = torch.ones_like(ids)
    torch.onnx.export(Enc(enc), (ids, att), str(out / "fp32.onnx"), input_names=["ids", "att"], output_names=["hid"],
                      dynamic_axes={"ids": {0: "b", 1: "t"}, "att": {0: "b", 1: "t"}, "hid": {0: "b", 1: "t"}},
                      opset_version=17, dynamo=False)
    from onnxruntime.quantization import quantize_dynamic, QuantType
    from onnxruntime.quantization.shape_inference import quant_pre_process
    quant_pre_process(str(out / "fp32.onnx"), str(out / "pre.onnx"), skip_symbolic_shape=True)
    # reduce_range: older processors without VNNI overflow with full 8-bit weights
    quantize_dynamic(str(out / "pre.onnx"), str(out / "encoder.int8.onnx"), per_channel=True, reduce_range=True,
                     weight_type=QuantType.QInt8, op_types_to_quantize=["MatMul", "Gemm", "Gather"])
    os.remove(out / "pre.onnx")
    os.remove(out / "fp32.onnx")
    shutil.copytree(src / "tokenizer", out / "tokenizer", dirs_exist_ok=True); shutil.copy(src / "config.json", out)
    for f in sorted(out.iterdir()):
        if f.is_file(): print(f.name, round(f.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
