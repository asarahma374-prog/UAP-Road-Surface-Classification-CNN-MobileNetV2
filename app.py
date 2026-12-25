from flask import Flask, render_template, request, jsonify
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageOps, UnidentifiedImageError
import numpy as np
import io
from road_guard import inspect, REFERENCE

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024
ROOT = Path(__file__).parent
MODELS = ROOT / "models"
NAMES = ["dry", "fresh_snow", "wet"]
MODEL_FILES = {"CNN":"final_cnn.keras","MobileNetV2":"final_mobilenetv2.keras"}
Image.MAX_IMAGE_PIXELS = 25_000_000

@lru_cache(maxsize=2)
def load(name):
    import tensorflow as tf
    return tf.keras.models.load_model(MODELS / MODEL_FILES[name], compile=False)

@app.get("/")
def index():
    return render_template("index.html")


@app.get("/analisis")
def analysis():
    ready = REFERENCE.exists() and all(
        (MODELS / filename).exists() for filename in MODEL_FILES.values()
    )
    example = request.args.get("contoh", "")
    return render_template(
        "analysis.html", ready=ready, example=example if example in NAMES else ""
    )


@app.get("/evaluasi")
def evaluation():
    return render_template("evaluation.html")


@app.get("/dataset")
def dataset():
    return render_template("dataset.html")


@app.get("/metodologi")
def methodology():
    return render_template("methodology.html")


@app.post("/predict")
def predict():
    f = request.files.get("image")
    if not f or not f.filename:
        return jsonify(error="Pilih foto terlebih dahulu."),400
    try:
        with Image.open(io.BytesIO(f.read())) as source:
            if source.width * source.height > 25_000_000:
                return jsonify(error="Resolusi foto terlalu besar."),400
            img = ImageOps.exif_transpose(source).convert("RGB")
            img.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return jsonify(error="File tidak dapat dibaca sebagai gambar JPG, PNG, atau WEBP."),400
    if min(img.size) < 32:
        return jsonify(error="Foto terlalu kecil. Gunakan minimal 32 × 32 piksel."),400
    try:
        guard = inspect(img)
        if not guard["accepted"]:
            return jsonify(status="rejected", validation=guard, results={})
        import tensorflow as tf
        x = tf.image.resize(np.asarray(img), (160,160)).numpy()[None,...]
        results = {}
        for name in MODEL_FILES:
            scores = np.asarray(load(name)(x,training=False).numpy()[0],dtype=float)
            if scores.shape != (3,) or not np.isfinite(scores).all():
                raise ValueError("Invalid model output")
            results[name] = {"label":NAMES[int(np.argmax(scores))],
                             "scores":{k:float(v) for k,v in zip(NAMES,scores)},
                             "confidence":float(np.max(scores))}
        same = results["CNN"]["label"] == results["MobileNetV2"]["label"]
        uncertain = min(v["confidence"] for v in results.values()) < .60
        state = "agree" if same and not uncertain else "uncertain" if same else "disagree"
        return jsonify(status=state, validation=guard, results=results)
    except FileNotFoundError:
        return jsonify(error="File model atau referensi belum tersedia di folder models."),503
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify(error="Prediksi gagal. Periksa file gambar dan model di terminal."),500

@app.errorhandler(413)
def too_large(e):
    return jsonify(error="Ukuran file maksimal 12 MB."),413

if __name__=="__main__":
    app.run(host="127.0.0.1",port=5000,debug=False)
