"""Inferensi RoadScope; independen dari framework UI dan Flask."""
import io
import threading
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from road_guard import inspect

MODELS = Path(__file__).resolve().parent / "models"
NAMES = ("dry", "fresh_snow", "wet")
MODEL_FILES = {"CNN": "final_cnn.keras", "MobileNetV2": "final_mobilenetv2.keras"}
MAX_BYTES = 12 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 25_000_000
_LOCK = threading.RLock()


def decode(data: bytes):
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Pilih gambar dengan ukuran maksimal 12 MB.")
    try:
        with Image.open(io.BytesIO(data)) as src:
            if src.width * src.height > 25_000_000:
                raise ValueError("Resolusi maksimum 25 juta piksel.")
            if src.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValueError("Gunakan JPG, PNG, atau WEBP.")
            image = ImageOps.exif_transpose(src).convert("RGB")
            image.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("File tidak dapat dibaca sebagai gambar.") from exc
    if min(image.size) < 32:
        raise ValueError("Ukuran gambar minimal 32 × 32 piksel.")
    return image


@lru_cache(maxsize=2)
def load(name):
    import tensorflow as tf
    return tf.keras.models.load_model(MODELS / MODEL_FILES[name], compile=False)


def predict(image, on_validated=None):
    """Validator asli, preprocessing 160×160, dan bobot asli tanpa training ulang."""
    validation = inspect(image)
    if not validation["accepted"]:
        return {"status": "rejected", "validation": validation, "results": {}}
    if on_validated:
        on_validated()
    with _LOCK:
        import tensorflow as tf
        x = tf.image.resize(np.asarray(image), (160, 160)).numpy()[None, ...]
        results = {}
        for name in MODEL_FILES:
            p = np.asarray(load(name)(x, training=False).numpy()[0], dtype=float)
            if p.shape != (3,) or not np.isfinite(p).all() or not np.isclose(p.sum(), 1, atol=.01):
                raise ValueError("Output model tidak valid.")
            results[name] = {"label": NAMES[int(p.argmax())], "confidence": float(p.max()),
                             "scores": dict(zip(NAMES, map(float, p)))}
    same = results["CNN"]["label"] == results["MobileNetV2"]["label"]
    uncertain = min(r["confidence"] for r in results.values()) < .60
    state = "disagree" if not same else "uncertain" if uncertain else "agree"
    return {"status": state, "validation": validation, "results": results}
