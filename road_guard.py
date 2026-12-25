"""Pemeriksaan awal domain citra. Bukan model pengenal objek dan bukan jaminan."""
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image

REFERENCE = Path(__file__).parent / "models" / "road_reference.npz"

def signature(image):
    """Ringkasan warna, tekstur, tepi dan distribusi terang/gelap."""
    a = np.asarray(image.convert("RGB").resize((96, 96), Image.Resampling.BILINEAR), dtype=np.float32) / 255
    gray = a @ np.array([.299,.587,.114],dtype=np.float32)
    sat = a.max(axis=2)-a.min(axis=2)
    gx = np.abs(np.diff(gray,axis=1)); gy = np.abs(np.diff(gray,axis=0))
    g = np.concatenate([gx.ravel(),gy.ravel()])
    q = [0.05,0.25,0.5,0.75,0.95]
    tiles = gray.reshape(4,24,4,24).transpose(0,2,1,3).reshape(16,24,24)
    tm = tiles.mean((1,2)); ts = tiles.std((1,2))
    # Pattern of texture rather than absolute resolution.
    lap = np.abs(4*gray[1:-1,1:-1]-gray[:-2,1:-1]-gray[2:,1:-1]-gray[1:-1,:-2]-gray[1:-1,2:])
    feat = np.r_[
        a.mean((0,1)), a.std((0,1)), np.quantile(gray,q),
        np.quantile(sat,q), sat.mean(), sat.std(),
        np.quantile(g,q), g.mean(), g.std(),
        (g>.025).mean(), (g>.08).mean(), (g>.18).mean(),
        gx.mean(), gy.mean(), lap.mean(), np.quantile(lap,.9),
        np.quantile(tm,[.1,.5,.9]), np.quantile(ts,[.1,.5,.9]),
        (gray>.93).mean(),(gray<.12).mean(),
        gray.std(), np.abs(a[:,:,0]-a[:,:,2]).mean(),
    ]
    return feat.astype(np.float32)

def document_like(image):
    """Heuristik untuk halaman terang dengan tinta gelap dan baris teks."""
    t = image.convert("RGB")
    t.thumbnail((512,512))
    a = np.asarray(t,dtype=np.float32)/255.
    gray = a @ np.array([.299,.587,.114],dtype=np.float32)
    chroma = a.max(2)-a.min(2)
    white = (gray>.91)&(chroma<.075)
    dark = (gray<.45)&(chroma<.25)
    if min(gray.shape)<48 or white.mean()<.53 or dark.mean()<.006:
        return False
    # Teks biasanya menimbulkan baris tinta bergantian dengan spasi putih.
    profile = dark.mean(1)
    active = profile>.012
    starts = np.count_nonzero(active[1:] & ~active[:-1])
    return bool(starts>=5 and np.quantile(profile,.3)<.007 and dark.mean()<.28)

def screen_like(image):
    """Deteksi konservatif UI/teks terang dan gelap dari struktur piksel."""
    t = image.convert("RGB")
    t.thumbnail((1200, 1200), Image.Resampling.BILINEAR)
    a = np.asarray(t, dtype=np.float32) / 255.
    gray = a @ np.array([.299, .587, .114], dtype=np.float32)
    if min(gray.shape) < 48:
        return False

    # Antarmuka biasanya memiliki area latar yang didominasi satu tingkat
    # kecerahan, berbeda dengan mayoritas tekstur permukaan alami.
    hist = np.bincount(np.rint(gray * 255).astype(np.int32).ravel(), minlength=256)
    nearby = np.convolve(hist, np.ones(9), mode="same")
    mode = int(np.argmax(nearby))
    dominance = nearby[mode] / gray.size
    if dominance < .45 or 100 <= mode <= 180:
        return False
    ink = gray > mode / 255 + .075 if mode < 100 else gray < mode / 255 - .075
    if not .003 <= ink.mean() <= .38:
        return False

    dx = np.abs(np.diff(gray, axis=1))
    dy = np.abs(np.diff(gray, axis=0))
    if (dx < .012).mean() < .55 or (dy < .012).mean() < .55:
        return False

    # Tepi garis yang melintasi banyak piksel sejajar (toolbar, panel,
    # separator), ditambah struktur baris teks.
    edge_x, edge_y = dx > .045, dy > .045
    horizontal_lines = np.count_nonzero(edge_y.mean(1) > .45)
    vertical_lines = np.count_nonzero(edge_x.mean(0) > .45)
    profile = edge_x.mean(1)
    active = profile > .012
    rows = np.count_nonzero(active[1:] & ~active[:-1])
    ui_frame = horizontal_lines >= 2 and vertical_lines >= 1
    text_rows = rows >= 7 and np.quantile(profile, .25) < .006
    return bool(ui_frame or (dominance > .75 and edge_x.mean() > .02 and ink.mean() > .018 and text_rows))

@lru_cache(maxsize=1)
def load_reference():
    with np.load(REFERENCE, allow_pickle=False) as f:
        return f["vectors"], f["center"], f["scale"], float(f["threshold"])

def distances(features, vectors, center, scale):
    x = (np.atleast_2d(features)-center)/scale
    # Mean Euclidean distance to the five nearest road-reference descriptors.
    d2 = np.maximum((x*x).sum(1)[:,None]+(vectors*vectors).sum(1)[None,:]-2*x@vectors.T,0)
    k = min(5, vectors.shape[0])
    return np.sqrt(np.partition(d2,k-1,axis=1)[:,:k]).mean(1)/np.sqrt(vectors.shape[1])

def inspect(image):
    lowres = np.asarray(image.convert("RGB").resize((96,96)), dtype=np.float32) / 255
    if float(lowres.std(axis=(0,1)).max()) < .002:
        return {"accepted":False,"reason":"Citra hampir seragam dan tidak memiliki tekstur yang dapat dianalisis.","method":"uniform"}
    if screen_like(image):
        return {"accepted":False,"reason":"Citra menyerupai screenshot, antarmuka aplikasi, atau halaman teks. Gunakan foto permukaan jalan.","method":"screen"}
    if document_like(image):
        return {"accepted":False,"reason":"Citra menyerupai halaman dokumen atau teks. Gunakan foto permukaan jalan.","method":"document"}
    vectors, center, scale, threshold = load_reference()
    distance = float(distances(signature(image),vectors,center,scale)[0])
    # Full-scene photos are unlike the original close-up patches; use a
    # central lower region only as a secondary, slightly stricter test.
    if image.width >= image.height*1.15:
        w,h=image.size
        patch=image.crop((int(.18*w),int(.48*h),int(.82*w),int(.95*h)))
        if not document_like(patch):
            distance=min(distance,float(distances(signature(patch),vectors,center,scale)[0]) * 1.20)
    accepted=distance<=threshold
    return {"accepted":bool(accepted),"reason": "Karakteristik citra cukup dekat dengan referensi jalan." if accepted else "Karakteristik warna dan tekstur berbeda dari referensi jalan. Coba foto yang lebih dekat ke permukaan.",
            "method":"reference","distance":round(distance,4),"threshold":round(threshold,4)}
