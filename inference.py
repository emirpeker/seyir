"""DenseNet121 D4 inference on a cropped copy of the photograph."""
import base64
from io import BytesIO
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "models/densenet121_d4.onnx"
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
            image = ImageOps.exif_transpose(source).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError) as exc:
        raise ValueError("Görüntü okunamadı. Geçerli bir JPG, PNG veya WebP dosyası seç.") from exc
    return image


def read_image(raw):
    return ImageOps.fit(decode(raw), (256, 256), method=Image.Resampling.LANCZOS)


def input_tensor(image):
    crop = image.crop((33, 33, 223, 223)).resize((224, 224), Image.Resampling.LANCZOS)
    x = (np.asarray(crop, dtype=np.float32) / 255.0 - MEAN) / STD
    return x.transpose(2, 0, 1)[None]


def predict(session, image):
    x = input_tensor(image)
    scores = []
    for turn in range(4):
        batch = np.ascontiguousarray(np.rot90(x, turn, axes=(2, 3)))
        logits = session.run(["logits"], {"image": batch})[0][0]
        p = np.exp(logits - logits.max())
        scores.append(p / p.sum())
    scores.append(np.mean(scores, axis=0))
    return np.array(scores).tolist()


def analyze(session, raw):
    image = decode(raw)
    square = ImageOps.fit(image, (256, 256), method=Image.Resampling.LANCZOS)
    buf = BytesIO()
    image.thumbnail((1440, 1440), Image.Resampling.LANCZOS)
    image.save(buf, format="WEBP", quality=90)
    return {"src": "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(),
            "scores": predict(session, square)}
