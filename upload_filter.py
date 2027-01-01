"""Check uploaded images before assigning a galaxy type."""
from PIL import Image

from inference import ROOT, crop_view, decode, image_url, predict, view_tensor

GALAXY_GATE = ROOT / "models/galaxy_gate.onnx"


def analyze_upload(session, gate, raw):
    framing = {"mode": "full"}
    image = decode(raw)
    view = crop_view(image, framing)
    margin = gate.run(["margin"], {"image": view_tensor(view)})[0].item()
    accepted = margin >= 0
    image.thumbnail((1440, 1440), Image.Resampling.LANCZOS)
    return {
        "src": image_url(image),
        "model_src": image_url(view, lossless=True) if accepted else None,
        "framing": framing,
        "scores": predict(session, view) if accepted else None,
    }
