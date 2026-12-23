"""Convert a D4 best.pt checkpoint and check the ONNX logits against PyTorch."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from torch import nn
from torchvision.models import densenet121

from train_d4 import SIGNATURE, ROOT
import sys

sys.path.insert(0, str(ROOT))
from models_info import KAGGLE_SHA256, KAGGLE_SOURCE  # noqa: E402


def export(source, target):
    state = torch.load(source, weights_only=True, map_location="cpu")
    if state.get("signature") != SIGNATURE or "val_metrics" not in state:
        raise ValueError("Sabit bölünmeli DenseNet121 D4 best.pt dosyası gerekli.")
    if not 1 <= state['epoch'] <= 10:
        raise ValueError("D4 epoch aralık dışında.")
    model = densenet121(weights=None)
    model.classifier = nn.Sequential(nn.Dropout(0.20), nn.Linear(model.classifier.in_features, 10))
    model.load_state_dict(state["model"])
    model.eval()
    sample = torch.randn(1, 3, 224, 224, generator=torch.Generator().manual_seed(42))
    target.parent.mkdir(exist_ok=True, parents=True)
    tmp = target.with_suffix('.partial.onnx')
    with torch.no_grad():
        reference = model(sample).numpy()
        torch.onnx.export(model, sample, str(tmp), input_names=["image"], output_names=["logits"],
                          opset_version=17, dynamo=False)
    runtime = ort.InferenceSession(str(tmp), providers=["CPUExecutionProvider"])
    predicted = runtime.run(None, {"image": sample.numpy()})[0]
    np.testing.assert_allclose(predicted, reference, rtol=1e-4, atol=1e-4)
    checksum = hashlib.sha256(source.read_bytes()).hexdigest()
    original = checksum == KAGGLE_SHA256
    info = dict(model="DenseNet121",trial="D4",origin='kaggle' if original else 'retrained',
                source=KAGGLE_SOURCE if original else None,
                device=state.get("device","cuda"),epoch=state["epoch"],validation=state["val_metrics"],
                checkpoint_sha256=checksum,
                onnx_sha256=hashlib.sha256(tmp.read_bytes()).hexdigest())
    target.with_suffix('.json').write_text(json.dumps(info,indent=2))
    tmp.replace(target)
    print(info, "Max absolute error", np.max(np.abs(predicted - reference)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--target", type=Path, default=Path("models/densenet121_d4.onnx"))
    args = parser.parse_args()
    export(args.source, args.target)
