"""Evaluate only after validation has selected a D4 checkpoint."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

import h5py
from PIL import Image
from train_d4 import HASHES
import hashlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from inference import input_tensor, new_session  # noqa: E402


def evaluate(h5, output, model):
    with np.load(ROOT / 'data/split.npz') as split:
        indices = split['test']
    if hashlib.sha256(indices.astype('<i8').tobytes()).hexdigest() != HASHES[2]:
        raise ValueError("Test indeksleri D4 veri ayrımıyla eşleşmiyor.")
    records = np.loadtxt(ROOT/'data/test_tahminleri.csv', dtype=int, delimiter=',', skiprows=1)
    np.testing.assert_array_equal(indices, records[:, 0])
    session = new_session(model)
    pred = np.empty_like(indices)
    with h5py.File(h5, 'r') as f:
        images = f['images']
        np.testing.assert_array_equal(f['ans'][:].reshape(-1)[indices], records[:, 1])
        if images.shape != (17736, 256, 256, 3) or images.dtype != np.uint8:
            raise ValueError("Galaxy10 DECaLS görüntü biçimi bekleniyor.")
        # Read aligned blocks once, applying the same crop as the app only to test images.
        block_size = 555
        count = 0
        for start in range(0, len(images), block_size):
            block = images[start:start + block_size]
            for pos in np.flatnonzero((indices >= start) & (indices < start + len(block))):
                image = Image.fromarray(block[indices[pos] - start])
                tensor = np.ascontiguousarray(input_tensor(image))
                logits = session.run(['logits'], {'image': tensor})[0]
                pred[pos] = logits.argmax()
                count += 1
                if count % 500 == 0:
                    print(count, '/', len(indices), flush=True)
        if count != len(indices):
            raise ValueError("Bazı test indeksleri veri kümesinin dışında.")
    cm = np.zeros((10,10), dtype=int)
    np.add.at(cm, (records[:,1],pred), 1)
    correct = int(cm.trace())
    metrics = {
        'n': len(pred), 'correct':correct, 'accuracy':correct/len(pred),
        'macro_f1':float((2*cm.diagonal()/(cm.sum(0)+cm.sum(1))).mean()),
        'same_as_kaggle':int(np.sum(records[:,2] == pred))
    }
    print(metrics)
    output.mkdir(exist_ok=True, parents=True)
    with (output/'d4_test.csv').open('w',newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['index','truth','kaggle_prediction','onnx_prediction'])
        writer.writerows(zip(indices, records[:,1], records[:,2], pred))
    (output/'d4_metrics.json').write_text(json.dumps(metrics,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('h5',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--model', type=Path, default=ROOT/'models/densenet121_d4.onnx')
    args=parser.parse_args()
    evaluate(args.h5,args.output,args.model)
