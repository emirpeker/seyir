import base64
import hashlib
import json
import unittest
from io import BytesIO

import numpy as np
from PIL import Image

from inference import MODEL, analyze, crop_view, decode, input_tensor, new_session, predict, read_image
from models_info import KAGGLE_SHA256, KAGGLE_SOURCE
from study import DATA, GALLERY, study
from upload_filter import GALAXY_GATE, analyze_upload


class PaperTests(unittest.TestCase):
    def test_d4_results(self):
        data = study()
        m = np.array(data["matrix"])
        self.assertEqual(m.shape, (10, 10))
        self.assertEqual(int(m.sum() - m.trace()), 323)
        self.assertEqual(m[6, 7], 38)
        self.assertEqual(m[0, 0], 80)
        self.assertIn([5, 0, 0], data["rows"])
        self.assertEqual(len(data["models"]), 5)
        ref = data["models"][0]
        self.assertEqual(round(100 * m.trace() / m.sum(), 2), float(ref["accuracy"]))
        for field in ["precision", "recall", "f1"]:
            macro = np.mean([row[field] for row in data["classes"]])
            self.assertEqual(round(macro * 100, 2), float(ref[field]))

    def test_gallery_and_curves(self):
        data = study()
        self.assertEqual({r[1] for r in data["rows"] if r[0] in GALLERY}, set(range(10)))
        self.assertEqual({int(p.stem) for p in (DATA / "gallery").glob("*.png")}, set(GALLERY))
        for curve in data["curves"].values():
            self.assertEqual((len(curve["train"]), len(curve["val"])), (10, 10))
        self.assertEqual(round(100 * data["curves"]["macro_f1"]["val"][-1], 2), 86.04)

    def test_common_split(self):
        with np.load(DATA/'split.npz') as split:
            full = np.concatenate([split[k] for k in ('train','val','test')])
            np.testing.assert_array_equal(np.sort(full), np.arange(17736))
            np.testing.assert_array_equal(split['test'], np.array(study()['rows'])[:, 0])


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.session = new_session()

    def test_model(self):
        info = json.loads(MODEL.with_suffix('.json').read_text())
        self.assertEqual(info['trial'], 'D4')
        self.assertEqual(info['origin'], 'kaggle')
        self.assertEqual(info['source'], KAGGLE_SOURCE)
        self.assertEqual(info['epoch'], 10)
        self.assertEqual(info['checkpoint_sha256'], KAGGLE_SHA256)
        self.assertAlmostEqual(info['validation']['macro_f1'], 0.8604226247562314)
        self.assertEqual(info['onnx_sha256'], hashlib.sha256(MODEL.read_bytes()).hexdigest())
        self.assertEqual(info['test']['n'], 2661)
        self.assertEqual(info['test']['same_as_kaggle'], 2661)
        self.assertEqual(info['test']['correct'], 2338)
        self.assertAlmostEqual(info['test']['macro_f1'], 0.8555381954)
        self.assertEqual(info['test']['accuracy'], info['test']['correct'] / 2661)

    def test_prediction_and_tta(self):
        for idx in [5, 9829, 221]:
            with self.subTest(idx=idx):
                raw = (DATA / "gallery" / f"{idx}.png").read_bytes()
                self.assertEqual(input_tensor(read_image(raw)).shape, (1, 3, 224, 224))
                out = np.asarray(analyze(self.session, raw)["scores"])
                self.assertEqual(out.shape, (5, 10))
                np.testing.assert_allclose(out.sum(axis=1), 1, atol=1e-6)
                np.testing.assert_allclose(out[4], out[:4].mean(axis=0), atol=1e-6)
                self.assertGreaterEqual(out.min(), 0)
                self.assertLessEqual(out.max(), 1)

    def test_kaggle_gallery_predictions(self):
        reference = {idx: pred for idx, _, pred in study()["rows"]}
        for idx in GALLERY:
            with self.subTest(idx=idx):
                raw = (DATA / "gallery" / f"{idx}.png").read_bytes()
                scores = analyze(self.session, raw)["scores"][0]
                self.assertEqual(int(np.argmax(scores)), reference[idx])

    def test_hubble(self):
        catalog = json.loads((DATA/'hubble/catalog.json').read_text())
        self.assertEqual(len(catalog), 8)
        for obj in catalog:
            raw = (DATA/'hubble'/f"{obj['id']}.jpg").read_bytes()
            self.assertTrue(obj['credit'])
            self.assertTrue(np.isfinite(analyze(self.session,raw)['scores']).all())

    def test_upload(self):
        with self.assertRaises(ValueError):
            read_image(b"not an image")
        with self.assertRaises(ValueError):
            read_image(bytes(8388609))
        for fmt in ["PNG", "JPEG", "WEBP"]:
            buf = BytesIO()
            Image.new("RGB", (640, 400)).save(buf, format=fmt)
            self.assertEqual(read_image(buf.getvalue()).size, (256, 256))

    def test_framing_uses_original_pixels(self):
        original = Image.new("RGB", (640, 320), (200, 30, 0))
        original.paste((20, 210, 0), (120, 0, 520, 320))
        buf = BytesIO()
        original.save(buf, format="PNG")
        raw = buf.getvalue()
        framed = analyze(self.session, raw, {"mode": "full"})
        source = base64.b64decode(framed["src"].split(",")[1])
        model_image = base64.b64decode(framed["model_src"].split(",")[1])
        with Image.open(BytesIO(source)) as shown, Image.open(BytesIO(model_image)) as view:
            self.assertEqual(shown.size, original.size)
            self.assertEqual(view.size, (224, 224))
            self.assertEqual(view.getpixel((10, 112)), (200, 30, 0))
            self.assertEqual(view.getpixel((10, 5)), (0, 0, 0))
            np.testing.assert_allclose(framed["scores"], predict(self.session, view))
        self.assertEqual(crop_view(original, None).getpixel((2, 112)), (20, 210, 0))
        crop = crop_view(original, {"mode": "crop", "x": .05, "y": .5, "zoom": 4})
        self.assertEqual(crop.getpixel((112, 112)), (200, 30, 0))
        with self.assertRaises(ValueError):
            crop_view(original, {"mode": "crop", "x": .5, "y": .5, "zoom": 0})
        self.assertEqual(crop_view(Image.new("RGB", (32000, 32)), {"mode": "full"}).size, (224, 224))

    def test_transparent_pixels_have_black_background(self):
        buf = BytesIO()
        Image.new("RGBA", (32, 32), (255, 0, 255, 0)).save(buf, format="PNG")
        self.assertEqual(decode(buf.getvalue()).getpixel((0, 0)), (0, 0, 0))

    def test_upload_checks_for_a_galaxy_before_predicting_a_type(self):
        gate = new_session(GALAXY_GATE)
        framing = {"mode": "full"}
        buf = BytesIO()
        Image.new("RGB", (256, 256), "black").save(buf, format="PNG")
        rejected = analyze_upload(None, gate, buf.getvalue())
        self.assertIsNone(rejected["scores"])
        self.assertIsNone(rejected["model_src"])

        raw = (DATA / "gallery/9829.png").read_bytes()
        result = analyze_upload(self.session, gate, raw)
        self.assertEqual(result["scores"], analyze(self.session, raw, framing)["scores"])


if __name__ == "__main__":
    unittest.main()
