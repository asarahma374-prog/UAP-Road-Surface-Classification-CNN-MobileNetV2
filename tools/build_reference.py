"""Build the road-reference validator from the original 9,000-image ZIP.

Optional reproduction only: python tools/build_reference.py path/to/dataset.zip
The application already ships with the generated reference and does not require this step.
"""
from pathlib import Path
import argparse, hashlib, io, json, random, sys, zipfile
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from road_guard import signature, distances, inspect, load_reference

CLASSES = ["dry","fresh_snow","wet"]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset",type=Path)
    args=parser.parse_args()
    rng=random.Random(42)
    sampler=random.Random(55)
    seen=set()
    splits={}
    with zipfile.ZipFile(args.dataset) as z:
        for cls in CLASSES:
            names=sorted(n for n in z.namelist() if f"/{cls}/" in n and n.lower().endswith((".jpg",".jpeg",".png",".bmp",".webp")))
            valid=[]
            for name in names:
                raw=z.read(name)
                try:
                    with Image.open(io.BytesIO(raw)) as im: im.load()
                except (OSError,ValueError): continue
                h=hashlib.sha256(raw).digest()
                if h not in seen: seen.add(h);valid.append(name)
            rng.shuffle(valid)
            ntrain=int(.70*len(valid)); nval=int(.15*len(valid))
            splits[cls]=(valid[:ntrain],valid[ntrain:ntrain+nval],valid[ntrain+nval:])
        print("Splits:",{c:[len(s) for s in splits[c]] for c in CLASSES})
        def read(name):
            with Image.open(io.BytesIO(z.read(name))) as im: return im.convert("RGB")
        def features(names):
            return np.stack([signature(read(name)) for name in names])
        refs=[];validation=[]
        for cls in CLASSES:
            refs.extend(sampler.sample(splits[cls][0],500))
            validation.extend(splits[cls][1])
        r=features(refs)
        center=np.median(r,axis=0)
        scale=np.maximum(np.quantile(r,.9,axis=0)-np.quantile(r,.1,axis=0),.035).astype(np.float32)
        vectors=((r-center)/scale).astype(np.float32)
        dv=distances(features(validation),vectors,center,scale)
        threshold=float(np.quantile(dv,.985))
        np.savez_compressed(ROOT/"models"/"road_reference.npz",vectors=vectors,center=center,scale=scale,threshold=threshold)
        load_reference.cache_clear()
        counts={}
        for cls in CLASSES:
            test=splits[cls][2]
            counts[cls]=[sum(inspect(read(n))["accepted"] for n in test),len(test)]
        metadata={"reference_count":len(refs),"calibration_count":len(validation),"threshold":threshold,"validation_descriptor_acceptance":float((dv<=threshold).mean()),"test_acceptance":counts,"notes":"Acceptance bukan akurasi klasifikasi dan tidak mengukur recall pada foto non-jalan.","seed":55}
        (ROOT/"models"/"guard_metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
        print(json.dumps(metadata,indent=2))
if __name__=="__main__": main()
