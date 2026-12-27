"""Run python verify_streamlit.py for complete inference smoke test.
Use --guard-only for preprocessor and validator without TensorFlow."""
import argparse
import io
from pathlib import Path
from PIL import Image
from inference import decode, predict, NAMES
from road_guard import inspect

parser=argparse.ArgumentParser()
parser.add_argument("--guard-only",action="store_true")
args=parser.parse_args()
root=Path(__file__).resolve().parent

for wrong in (b"not an image", b""):
    try:
        decode(wrong)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid input accepted")
buf=io.BytesIO()
Image.new("RGB",(160,160),"white").save(buf,format="PNG")
assert predict(decode(buf.getvalue()))["status"]=="rejected"
print("PASS: file tidak valid dan citra seragam ditolak sebelum inferensi")
for k in NAMES:
    img=decode((root/"static"/"examples"/(k+".jpg")).read_bytes())
    guard=inspect(img)
    assert guard["accepted"], guard
    print("PASS: validator",k)
    if not args.guard_only:
        result=predict(img)
        assert set(result["results"])=={"CNN","MobileNetV2"}
        for name,r in result["results"].items():
            assert r["label"] in NAMES and abs(sum(r["scores"].values())-1)<.01
            print(f"{k:12s} | {name:12s} | {r['label']:12s} {r['confidence']:.2%}")
print("PASS: selesai" + (" (validator saja; model belum diuji)" if args.guard_only else " (kedua model berhasil inferensi; prediksi tidak harus benar semua)"))
