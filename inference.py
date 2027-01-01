"""DenseNet121 D4 inference on a cropped copy of the photograph."""
import base64
import math
from io import BytesIO
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "models/densenet121_d4.onnx"
GALAXY_GATE = ROOT / "models/galaxy_gate.onnx"
MAX_BYTES = 8 * 1024 * 1024
MEAN = np.array([.485, .456, .406], dtype=np.float32)
STD = np.array([.229, .224, .225], dtype=np.float32)


def new_session(model=MODEL):
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    return ort.InferenceSession(str(model), sess_options=options, providers=["CPUExecutionProvider"])


def decode(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("En fazla 8 MB boyutunda bir dosya seç.")
    try:
        with Image.open(BytesIO(raw), formats=["PNG", "JPEG", "WEBP"]) as source:
            if source.width * source.height > 16_000_000 or min(source.size) < 32:
                raise ValueError("Görsel en az 32 × 32 piksel ve en fazla 16 megapiksel olmalı.")
            if getattr(source, "is_animated", False):
                raise ValueError("Tek kareli bir galaksi görseli seç.")
            oriented = ImageOps.exif_transpose(source)
            if "A" in oriented.getbands() or "transparency" in oriented.info:
                foreground = oriented.convert("RGBA")
                background = Image.new("RGBA", foreground.size, (0, 0, 0, 255))
                image = Image.alpha_composite(background, foreground).convert("RGB")
            else:
                image = oriented.convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError) as exc:
        raise ValueError("Görüntü okunamadı. Geçerli bir JPG, PNG veya WebP dosyası seç.") from exc
    return image


def read_image(raw):
    return ImageOps.fit(decode(raw), (256, 256), method=Image.Resampling.LANCZOS)


def model_view(square):
    return square.crop((33, 33, 223, 223)).resize((224, 224), Image.Resampling.LANCZOS)


def input_tensor(square):
    return view_tensor(model_view(square))


def view_tensor(view):
    x = (np.asarray(view, dtype=np.float32) / 255.0 - MEAN) / STD
    return x.transpose(2, 0, 1)[None]


def predict(session, view):
    x = view_tensor(view)
    scores = []
    for turn in range(4):
        batch = np.ascontiguousarray(np.rot90(x, turn, axes=(2, 3)))
        logits = session.run(["logits"], {"image": batch})[0][0]
        p = np.exp(logits - logits.max())
        scores.append(p / p.sum())
    scores.append(np.mean(scores, axis=0))
    return np.array(scores).tolist()


def image_url(image, lossless=False):
    buf = BytesIO()
    image.save(buf, format="WEBP", quality=90, lossless=lossless)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def crop_view(image, framing):
    if framing is None:
        square = ImageOps.fit(image, (256, 256), method=Image.Resampling.LANCZOS)
        return model_view(square)
    if not isinstance(framing, dict):
        raise ValueError("Kadraj bilgisi okunamadı.")
    if framing.get("mode") == "full":
        scale = 224 / max(image.size)
        size = tuple(max(1, round(edge * scale)) for edge in image.size)
        scaled = image.resize(size, Image.Resampling.LANCZOS)
        view = Image.new("RGB", (224, 224))
        view.paste(scaled, ((224 - scaled.width) // 2, (224 - scaled.height) // 2))
        return view
    if framing.get("mode") != "crop":
        raise ValueError("Kadraj bilgisi okunamadı.")
    bounds = [framing.get(key) for key in ("x", "y", "zoom")]
    if any(type(value) not in (float, int) for value in bounds):
        raise ValueError("Kadraj bilgisi okunamadı.")
    x, y, zoom = bounds
    if not (0 <= x <= 1 and 0 <= y <= 1 and 1 <= zoom <= 4):
        raise ValueError("Kadraj sınırların dışında.")
    width, height = image.size
    size = max(1, math.floor(min(width, height) / zoom))
    left = min(width - size, max(0, round(x * width - size / 2)))
    top = min(height - size, max(0, round(y * height - size / 2)))
    square = image.resize((256, 256), Image.Resampling.LANCZOS,
                          box=(left, top, left + size, top + size))
    return model_view(square)


def analyze(session, raw, framing=None, gate=None):
    image = decode(raw)
    view = crop_view(image, framing)
    # The binary model returns a signed margin. Zero is its decision boundary.
    accepted = gate is None or gate.run(["margin"], {"image": view_tensor(view)})[0].item() >= 0
    image.thumbnail((1440, 1440), Image.Resampling.LANCZOS)
    return {
        "src": image_url(image),
        "model_src": image_url(view, lossless=True) if accepted else None,
        "framing": framing,
        "scores": predict(session, view) if accepted else None,
    }
