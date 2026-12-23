"""Reproduce the D4 training recipe on a local Galaxy10 DECaLS copy."""
import argparse
import hashlib
import json
import random
import time
from pathlib import Path

import h5py
import numpy as np
import torch
from PIL import Image
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision.models import DenseNet121_Weights, densenet121

ROOT = Path(__file__).resolve().parents[1]
HASHES = [
    "f45f65541e3bf68e1e3844572afe70a76a6c214b7447d11e69431aef0537b7cb",
    "ba3c5024f9da6df85ffea76fe4e7c022b4d480d5b5b40ba69f9c2169a712959f",
    "8e91ab652b33c4de838d9d30f0b677c79c84e6001b8557b41573ff20027fd010",
]
SETTINGS = dict(backbone_lr=1e-4, classifier_lr=3e-4, weight_decay=.01, dropout=.2,
                label_smoothing=.05, weighted=False)
SIGNATURE = dict(protocol='sabit-224-v1', trial='D4', settings=SETTINGS, seed=42,
                 batch_size=32, max_epochs=10, split=HASHES)
MEAN = torch.tensor([.485, .456, .406]).view(3, 1, 1)
STD = torch.tensor([.229, .224, .225]).view(3, 1, 1)


def prepare(h5, out):
    with np.load(ROOT / 'data/split.npz') as z:
        ids = [z[k] for k in ('train','val','test')]
    assert [hashlib.sha256(x.astype('<i8').tobytes()).hexdigest() for x in ids] == HASHES
    cache = out / 'galaxy224.npy'
    with h5py.File(h5) as f:
        raw = f['images']
        assert raw.shape == (17736, 256, 256, 3) and raw.dtype == np.uint8
        labels = f['ans'][:].reshape(-1).astype('int64')
        if not cache.exists():
            temp = out / 'galaxy224.partial'
            x = np.lib.format.open_memmap(temp, mode='w+', dtype='uint8', shape=(17736,224,224,3))
            for start in range(0, len(raw), 555):
                block = raw[start:start+555]
                for j, im in enumerate(block):
                    x[start+j] = np.asarray(Image.fromarray(im[33:223,33:223]).resize((224,224),Image.Resampling.LANCZOS))
                print('Prepared', start + len(block), flush=True)
            x.flush()
            del x
            temp.replace(cache)
    return np.load(cache, mmap_mode='r'), labels, ids


class Galaxies(Dataset):
    def __init__(self, x, y, ids, augment=False):
        self.x, self.y, self.ids, self.augment = x, y, ids, augment

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        idx = self.ids[i]
        image = torch.from_numpy(self.x[idx].copy()).permute(2,0,1).float()/255.
        if self.augment:
            image = torch.rot90(image, int(torch.randint(0,4,()).item()), (1,2))
            image = torch.clamp(image * torch.empty(1).uniform_(.9,1.1).item(), 0., 1.)
        return ((image-MEAN)/STD).contiguous(), int(self.y[idx])


def save(path, **data):
    temp = path.with_suffix('.tmp')
    torch.save(data, temp)
    temp.replace(path)


def seed(n):
    random.seed(n)
    np.random.seed(n)
    torch.manual_seed(n)


@torch.inference_mode()
def evaluate(net, loader, device):
    net.eval()
    cm = np.zeros((10,10), dtype=int)
    for x,y in loader:
        preds = net(x.to(device)).argmax(1).cpu().numpy()
        np.add.at(cm, (y.numpy(),preds), 1)
    return dict(accuracy=float(cm.trace()/cm.sum()),
                macro_f1=float((2*cm.diagonal()/(cm.sum(0)+cm.sum(1))).mean()))


def main(h5, out):
    out.mkdir(parents=True,exist_ok=True)
    torch.set_num_threads(2)
    device = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    print('D4', device, torch.__version__, flush=True)
    x,y,(train,val,_) = prepare(h5, out)
    generator = torch.Generator()
    loader = DataLoader(Galaxies(x,y,train,True), batch_size=32, shuffle=True, generator=generator)
    valid = DataLoader(Galaxies(x,y,val), batch_size=32)
    seed(42)
    model = densenet121(weights=DenseNet121_Weights.IMAGENET1K_V1)
    model.classifier = nn.Sequential(nn.Dropout(.2), nn.Linear(model.classifier.in_features,10))
    model.to(device)
    optimizer = torch.optim.AdamW([dict(params=model.features.parameters(),lr=1e-4),
                                    dict(params=model.classifier.parameters(),lr=3e-4)],weight_decay=.01)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer,T_max=8,eta_min=1e-6)
    history, best = [], -1.
    if (out/'last.pt').exists():
        state = torch.load(out/'last.pt', map_location='cpu', weights_only=True)
        assert state['signature'] == SIGNATURE
        model.load_state_dict(state['model'])
        optimizer.load_state_dict(state['optimizer'])
        scheduler.load_state_dict(state['scheduler'])
        history, best = state['history'], state['best']
        del state
    for epoch in range(len(history)+1,11):
        if (out/'stop').exists():
            break
        seed(42+epoch)
        generator.manual_seed(42+epoch)
        begin = time.monotonic()
        model.train()
        model.features.requires_grad_(epoch>2)
        if epoch<=2:
            model.features.eval()
        for m in model.features.modules():
            if isinstance(m,nn.BatchNorm2d):
                m.eval()
        for batch,(inputs,labels) in enumerate(loader,1):
            if (out/'stop').exists():
                return
            optimizer.zero_grad(set_to_none=True)
            loss = nn.functional.cross_entropy(model(inputs.to(device)),labels.to(device),label_smoothing=.05)
            if not torch.isfinite(loss):
                raise RuntimeError('Non-finite loss')
            loss.backward()
            optimizer.step()
            if batch in (1,10) or batch%50==0:
                print('epoch',epoch,'batch',batch,'of',len(loader),'seconds',round(time.monotonic()-begin,1),flush=True)
        metrics = evaluate(model,valid,device)
        if epoch>2:
            scheduler.step()
        history.append(dict(epoch=epoch,**metrics,seconds=time.monotonic()-begin))
        print(history[-1],flush=True)
        common = dict(signature=SIGNATURE,epoch=epoch,model=model.state_dict(),origin='retrained',device=device)
        if metrics['macro_f1']>best:
            best = metrics['macro_f1']
            save(out/'best.pt',**common,val_metrics=metrics)
        save(out/'last.pt', **common,optimizer=optimizer.state_dict(),scheduler=scheduler.state_dict(),history=history,best=best)
        (out/'history.json').write_text(json.dumps(history,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('h5',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    main(args.h5,args.out)
