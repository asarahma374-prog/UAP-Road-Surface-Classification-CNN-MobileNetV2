"""RoadScope · Pastel Scrapbook — Streamlit UI, no Flask server required."""
from pathlib import Path
import base64
import html
import io
import json
import logging
import uuid

import pandas as pd
import streamlit as st
from inference import decode, predict

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
LABELS = {"dry":"Kering", "wet":"Basah", "fresh_snow":"Salju baru"}
COLORS = {"dry":"#d5a25d", "wet":"#739eac", "fresh_snow":"#b39bda"}
METRICS = {"CNN":(78.46,78.09,.4797), "MobileNetV2":(80.90,80.94,.4300)}
PAGES = ("Ringkasan", "Analisis foto", "Evaluasi model", "Dataset", "Metodologi")
ICONS = ("⌂", "◎", "▥", "▧", "≡")
THEMES = {
    "Blush Pink": ("#b34f7b","#f7c8dc","#fff8ee","#e8def7","#dbe9c9","#fff0bc"),
    "Lavender": ("#7653a6","#e8d9fb","#fcf8ff","#ddd3f7","#dbe9c9","#fff0bc"),
    "Matcha": ("#547847","#dcebc8","#f9fbef","#e5def5","#deedc9","#f8e9b8"),
}

st.set_page_config(page_title="RoadScope · Pastel Scrapbook", page_icon="🌷", layout="wide", initial_sidebar_state="expanded")


def esc(x):
    return html.escape(str(x), quote=True)


@st.cache_data
def asset_uri(name, mime):
    return "data:" + mime + ";base64," + base64.b64encode((STATIC / name).read_bytes()).decode()


@st.cache_data
def style_assets():
    fonts = "".join(
        "@font-face{font-family:" + family + ";src:url('" + asset_uri("fonts/" + filename, "font/ttf") + "');font-weight:" + weight + ";font-style:" + italic + ";font-display:swap}"
        for family, filename, weight, italic in [
            ("RoadFraunces","Fraunces_700Bold.ttf","700","normal"),
            ("RoadFraunces","Fraunces_400Regular_Italic.ttf","400","italic"),
            ("RoadNunito","Nunito_400Regular.ttf","400","normal"),
            ("RoadNunito","Nunito_700Bold.ttf","700","normal"),
        ]
    )
    return fonts + (STATIC / "scrapbook.css").read_text(encoding="utf-8")


def raw(markup):
    st.markdown(markup, unsafe_allow_html=True)


def go(page, example=None):
    st.session_state.page = page
    st.session_state.transition = uuid.uuid4().hex
    if example:
        choose_example(example)


def choose_example(key):
    st.session_state.photo = (STATIC / "examples" / (key+".jpg")).read_bytes()
    st.session_state.filename = key + ".jpg (contoh)"
    st.session_state.result = None
    st.session_state.upload_version += 1


def reset_photo():
    st.session_state.photo = None
    st.session_state.filename = ""
    st.session_state.result = None
    st.session_state.upload_version += 1


def receive_upload():
    f = st.session_state.get("upload_" + str(st.session_state.upload_version))
    st.session_state.photo = f.getvalue() if f else None
    st.session_state.filename = f.name if f else ""
    st.session_state.result = None


for key, val in {"page":"Ringkasan","transition":uuid.uuid4().hex,"motion":True,
                 "theme":"Blush Pink","photo":None,"filename":"","result":None,"upload_version":0}.items():
    if key not in st.session_state:
        st.session_state[key] = val

with st.sidebar:
    raw('<div class="brand"><div class="brand-logo">R✦</div><div><strong>RoadScope</strong><br><small>UAP Pembelajaran Mesin</small></div></div>')
    for i,page in enumerate(PAGES):
        st.button(ICONS[i]+"  "+page, key="nav_"+str(i), use_container_width=True,
                  type="primary" if st.session_state.page==page else "secondary", on_click=go,args=(page,))
    st.divider()
    st.selectbox("Palet warna", list(THEMES), key="theme")
    st.toggle("Animasi halaman", key="motion")
    raw('<div class="author"><b>Asa Saila Rahma</b>202310370311201<br>Informatika · UMM</div>')

rose,pink,cream,lilac,mint,yellow = THEMES[st.session_state.theme]
cursor = asset_uri("cursors/pink-arrow.png","image/png")
pointer = asset_uri("cursors/pink-pointer.png","image/png")
extra = f":root{{--rose:{rose};--pink:{pink};--cream:{cream};--lilac:{lilac};--mint:{mint};--yellow:{yellow}}}"
extra += f"""@media(pointer:fine){{[data-testid="stAppViewContainer"]{{cursor:url('{cursor}') 1 1,auto}} button,a,[role="button"]{{cursor:url('{pointer}') 6 1,pointer!important}}}}"""
if not st.session_state.motion:
    extra += "*,*::before,*::after{animation:none!important;transition:none!important}.tear,.road-bloom,.road-wipe,.count-preview{display:none!important}"
raw("<style>"+style_assets()+extra+"</style>")
# A distinct opening once per Streamlit session; subsequent real navigation
# gets a short reveal, not a new opening on every widget rerun.
if st.session_state.get("last_transition") != st.session_state.transition:
    first_open = not st.session_state.get("opening_seen", False)
    page_index = PAGES.index(st.session_state.page)
    if st.session_state.motion:
        if first_open:
            petals = "".join(
                f'<i class="bloom-petal" style="--angle:{i*45}deg;--petal-delay:{.06*i:.2f}s"></i>'
                for i in range(8)
            )
            raw(f'<div class="road-bloom" aria-hidden="true" data-transition="{st.session_state.transition}">'
                '<div class="bloom-halo"></div><div class="bloom-scene">'
                f'<div class="bloom-flower">{petals}<span class="bloom-center">R✦</span></div>'
                '<div class="bloom-wordmark">RoadScope</div>'
                '<div class="bloom-subtitle">Klasifikasi kondisi permukaan jalan</div>'
                '<div class="bloom-stroke"></div></div></div>')
        elif page_index in (3, 4):
            raw(f'<div class="tear tear-{page_index}" aria-hidden="true" data-transition="{st.session_state.transition}">'
                f'<span>{esc(st.session_state.page)} ✧</span></div>')
        else:
            raw(f'<div class="road-wipe wipe-{page_index}" aria-hidden="true" data-transition="{st.session_state.transition}">'
                f'<div class="wipe-paper"></div><span>{esc(st.session_state.page)} ✦</span></div>')
    st.session_state.opening_seen = True
    st.session_state.last_transition = st.session_state.transition


def mast(title, description, symbol, tone=""):
    raw(f'<div class="page-title {tone}"><h1>{esc(title)}</h1><p>{esc(description)}</p><span class="page-symbol" aria-hidden="true">{symbol}</span></div>')


def stat(label, number, caption, tone, symbol):
    # Real, accessible metric remains in the DOM. An aria-hidden CSS counter
    # is only a decorative reveal. Decimal metrics resolve to exact values.
    num_text = str(number)
    counter_data = num_text.replace(".", "")
    count_html = ""
    if counter_data.isdigit():
        count_html = (f'<span class="count-preview" aria-hidden="true" style="--goal:{int(counter_data)}"></span>')
    elif num_text.endswith("%") and num_text[:-1].replace(",", "").isdigit():
        whole = int(num_text.split(",")[0].rstrip("%"))
        count_html = (f'<span class="count-preview count-percent" aria-hidden="true" style="--goal:{whole}"></span>')
    has_counter = " has-counter" if count_html and st.session_state.motion else ""
    value_html = (f'<strong class="stat-number{has_counter}"><span class="count-real">{esc(number)}</span>{count_html}</strong>')
    raw(f'<div class="stat {tone}"><span class="symbol" aria-hidden="true">{symbol}</span><label>{esc(label)}</label>{value_html}<small>{esc(caption)}</small></div>')


def photo_card(key):
    return f'<div class="tape-card"><i class="tape"></i><img src="{asset_uri("examples/"+key+".jpg","image/jpeg")}" alt="Contoh jalan {LABELS[key]}"><h3>{LABELS[key]}</h3></div>'


def bars(rows):
    return "".join(f'<div class="score-row" style="--row-delay:{i*.10:.2f}s"><span>{esc(label)}</span><div class="score-track" role="meter" aria-label="{esc(label)}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{value:.2f}"><i style="--w:{max(0,min(value,100)):.2f}%;--bar:{color}"></i></div><b>{value:.2f}%</b></div>' for i,(label,value,color) in enumerate(rows))


def overview():
    cards = "".join(f'<div class="polaroid"><i class="tape"></i><img src="{asset_uri("examples/"+k+".jpg","image/jpeg")}" alt="Permukaan {LABELS[k]}"><span>{LABELS[k]}</span></div>' for k in ("dry","wet","fresh_snow"))
    raw(f'<div class="hero"><div><div class="kicker">Image classification · UAP 2026</div><h1>Every road<br>tells a <span class="hero-em">story.</span></h1><p>Kenali permukaan jalan kering, basah, atau salju baru melalui dua model deep learning. Bandingkan hasilnya dalam satu ruang eksperimen.</p></div><div class="photo-stack">{cards}<span class="spark s1">✦</span><span class="spark s2">✧</span><span class="spark s3">✦</span></div></div>')
    c1,c2=st.columns([1,1])
    with c1: st.button("Mulai analisis foto  →", type="primary", use_container_width=True, on_click=go,args=("Analisis foto",))
    with c2: st.button("Jelajahi hasil eksperimen  →", use_container_width=True,on_click=go,args=("Evaluasi model",))
    st.subheader("Eksperimen dalam angka")
    cols=st.columns(4)
    values=[("Citra bersih","8.999","1 duplikat dihapus","butter","✷"),("Data uji","1.351","Tidak dipakai saat training","lilac","▧"),("Akurasi CNN","78,46%","Model dari awal","rose","♡"),("Akurasi MobileNetV2","80,90%","Transfer learning","mint","✦")]
    for c,vals in zip(cols,values):
        with c: stat(*vals)
    st.subheader("Pilih contoh permukaan")
    for c,k in zip(st.columns(3),("dry","wet","fresh_snow")):
        with c:
            raw(photo_card(k))
            st.button("Analisis "+LABELS[k],key="home_"+k,use_container_width=True,on_click=go,args=("Analisis foto",k))
    raw('<div class="note neutral"><b>Model terbaik pada data uji: MobileNetV2.</b> Akurasi lebih tinggi 2,44 poin persentase; Macro-F1 lebih tinggi 2,85 poin. Kedua model masih dapat salah, terutama pada permukaan kering dan basah.</div>')


def preview_uri(image):
    # Preview only: preserve the original RGB image for inference.
    thumbnail = image.copy()
    thumbnail.thumbnail((1200, 1200))
    buf = io.BytesIO()
    thumbnail.save(buf, format="JPEG", quality=87)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def photo_preview(image=None, uri=None, filename="", stage="", result_note=""):
    """Paint the preview on the real Streamlit dropzone, not a second frame.

    Native drag/drop, keyboard and Upload button remain intact. The background
    is display-only; inference receives the unchanged decoded RGB image.
    """
    if image is None:
        return '<div class="road-photo-note">Tarik foto ke frame di atas atau klik Upload.</div>'
    target = '[data-testid="stFileUploaderDropzone"]'
    ratio = image.width / image.height
    fit_width = min(100.0, 100.0 * ratio / (16 / 10))
    fit_height = min(100.0, 100.0 * (16 / 10) / ratio)
    # JSON quoting handles the data URL and the fixed scan phase label.
    css = (f"{target}{{background-image:url({json.dumps(uri)})!important;"
           f"--scan-width:{fit_width:.6f}%;--scan-top:{(100-fit_height)/2:.6f}%;"
           f"--scan-bottom:{(100+fit_height)/2:.6f}%;}}"
           f'{target} [data-testid="stFileUploaderDropzoneInstructions"]{{visibility:hidden!important;}}'
           f'{target} button{{position:absolute!important;top:12px;left:12px;z-index:5;'
           'background:var(--paper)!important;color:var(--ink)!important;box-shadow:0 3px 12px #432b4030;}')
    if stage:
        css += (f'{target}::before{{content:"";display:block;position:absolute;'
                'left:50%;transform:translateX(-50%);top:var(--scan-top);width:var(--scan-width);'
                'height:3px;z-index:2;background:#fff1f8;box-shadow:0 0 8px 2px var(--rose),'
                '0 0 25px 6px var(--rose);animation:native-photo-scan 1.6s ease-in-out infinite alternate;'
                'pointer-events:none;}')
        css += (f'{target}::after{{content:{json.dumps(stage,ensure_ascii=False)};position:absolute;'
                'left:50%;bottom:12px;transform:translateX(-50%);z-index:4;'
                'max-width:calc(100% - 24px);background:var(--paper);color:var(--ink);'
                'border:1px solid var(--line);border-radius:30px;padding:7px 13px;'
                'font-size:12px;font-weight:800;text-align:center;pointer-events:none;}')
    caption = (f'<div class="road-photo-caption"><span title="{esc(filename)}">{esc(filename)}</span>'
               f'<small>{image.width} × {image.height} piksel · RGB</small></div>')
    note = f'<div class="road-photo-note" role="status">{esc(result_note)}</div>' if result_note else ""
    status = f'<span class="road-sr-only" role="status">{esc(stage)}</span>' if stage else ""
    return "<style>"+css+"</style>"+caption+note+status


def analysis():
    mast("Analisis foto","Unggah foto permukaan jalan atau gunakan sampel data uji.", "◎")
    left,right=st.columns([1,1.08],gap="medium")
    image=None
    with left:
        with st.container(border=True):
            st.subheader("Foto permukaan")
            st.file_uploader("Tarik foto ke frame atau klik Upload · JPG, PNG, WEBP (maks. 12 MB)",type=["jpg","jpeg","png","webp"], key="upload_"+str(st.session_state.upload_version),on_change=receive_upload)
            preview = st.empty()
            uri = None
            filename = st.session_state.filename
            if st.session_state.photo:
                try:
                    image = decode(st.session_state.photo)
                    uri = preview_uri(image)
                except ValueError as exc:
                    st.error(str(exc))
            # Preview and scan are CSS on the native file uploader above.
            # It remains the genuine drop target during every UI state.
            def render_preview(stage="", result_note=""):
                preview.markdown(photo_preview(image, uri, filename, stage, result_note),
                                 unsafe_allow_html=True)

            render_preview(result_note="Pemeriksaan selesai." if st.session_state.result and st.session_state.result["status"]=="rejected"
                           else "Analisis selesai." if st.session_state.result is not None else "")
            st.caption("Contoh citra dari dataset")
            for c,k in zip(st.columns(3),("dry","wet","fresh_snow")):
                with c: st.button(LABELS[k],key="sample_"+k,use_container_width=True,on_click=choose_example,args=(k,))
            a,b=st.columns([1,2])
            with a: st.button("Reset",use_container_width=True,on_click=reset_photo)
            with b: run=st.button("Analisis kedua model ✦",type="primary",disabled=image is None,use_container_width=True)
            if run and image is not None:
                st.session_state.result=None
                render_preview(stage="Memeriksa karakteristik citra…")
                def validated():
                    render_preview(stage="Menjalankan CNN + MobileNetV2…")
                try:
                    result=predict(image,on_validated=validated)
                    st.session_state.result=result
                    if result["status"]=="agree" and st.session_state.motion:
                        pieces = "".join(f'<i style="--x:{(i*37)%100}%;--delay:{i%7*.075}s;--spin:{180+(i%5)*80}deg;--confetti:{(pink,lilac,mint,yellow,rose)[i%5]}"></i>' for i in range(28))
                        raw('<div class="confetti" aria-hidden="true">'+pieces+'</div>')
                except Exception:
                    logging.exception("RoadScope inference failed")
                    st.error("Prediksi gagal. Periksa dependensi, file model, dan log terminal.")
                finally:
                    render_preview(result_note="Pemeriksaan selesai." if st.session_state.result and st.session_state.result["status"]=="rejected"
                                   else "Analisis selesai." if st.session_state.result is not None else "")
    with right:
        with st.container(border=True):
            st.subheader("Hasil pembacaan")
            result=st.session_state.result
            if result is None:
                raw('<div class="note neutral">Probabilitas dan keputusan kedua model akan muncul di sini setelah analisis.</div>')
            elif result["status"]=="rejected":
                raw('<div class="note bad"><b>Citra tidak diteruskan ke model.</b><br>'+esc(result["validation"]["reason"])+'</div>')
                st.caption("Tidak ada prediksi kelas untuk gambar ini.")
            else:
                headings={"agree":("good","Model sepakat","Kedua model memprediksi kelas yang sama. Bukan jaminan benar."),
                          "uncertain":("neutral","Confidence rendah","Setidaknya satu model di bawah 60%. Periksa kembali foto."),
                          "disagree":("","Model berbeda","Kedua model memilih kelas berbeda. Periksa foto secara manual.")}
                tone,title,detail=headings[result["status"]]
                raw(f'<div class="note {tone}"><b>{title}</b><br>{detail}</div>')
                for name,r in result["results"].items():
                    rows=[(LABELS[k],r["scores"][k]*100,COLORS[k]) for k in ("dry","wet","fresh_snow")]
                    raw(f'<div class="modelcard"><div class="topline"><h3>{name}</h3><small>Akurasi uji {METRICS[name][0]:.2f}%</small></div><div class="topline"><div class="verdict">{LABELS[r["label"]]}</div><b>{100*r["confidence"]:.2f}%</b></div>{bars(rows)}</div>')
                st.caption("Confidence adalah skor keluaran model untuk foto ini, bukan akurasi pada foto tersebut.")
                st.download_button("Unduh hasil JSON",json.dumps(result,ensure_ascii=False,indent=2),"hasil_roadscope.json","application/json",use_container_width=True)
            st.caption("Pemeriksaan awal adalah heuristik, bukan jaminan semua objek asing akan ditolak. RoadScope bukan alat penentu keselamatan berkendara.")


def evaluation():
    mast("Evaluasi model","Kinerja CNN dan MobileNetV2 pada 1.351 citra test set yang sama.","▥","lilac")
    a,b,c=st.columns(3)
    with a: stat("Akurasi CNN","78,46%","Macro-F1 78,09%","rose","♡")
    with b: stat("Akurasi MobileNetV2","80,90%","Macro-F1 80,94%","mint","✦")
    with c: stat("Selisih akurasi","+2,44 pp","Transfer learning unggul","butter","✷")
    a,b=st.columns([1.4,1])
    with a:
        with st.container(border=True):
            st.subheader("Perbandingan metrik")
            for i,label in enumerate(("Akurasi","Macro-F1")):
                st.markdown("**"+label+"**")
                raw(bars([(name,vals[i],color) for (name,vals),color in zip(METRICS.items(),("#ce94ad","#90ad78"))]))
            st.table(pd.DataFrame([{"Model":n,"Test loss":v[2]} for n,v in METRICS.items()]).set_index("Model"))
    with b:
        raw('<div class="note good"><b>MobileNetV2 lebih unggul.</b><br><br>Transfer learning memperoleh akurasi dan Macro-F1 lebih tinggi serta test loss lebih rendah. Selisih akurasi 2,44 poin persentase belum membuktikan signifikansi statistik.</div>')
        raw('<div class="note neutral"><b>Catatan eksperimen</b><br>Kedua model lebih sulit membedakan jalan kering dan basah daripada salju baru.</div>')
    st.subheader("Grafik eksperimen")
    tabs=st.tabs(["Accuracy","Loss","Confusion matrix"])
    for tab,suffix in zip(tabs,("accuracy","loss","matrix")):
        with tab:
            for c,model,prefix in zip(st.columns(2),METRICS,("cnn","mobile")):
                with c:
                    st.markdown("**"+model+"**")
                    path=STATIC/"evaluation"/(prefix+"_"+suffix+".png")
                    st.image(str(path),use_container_width=True)
                    st.download_button("Simpan grafik "+model,path.read_bytes(),path.name,"image/png",key="plot_"+prefix+suffix)
    st.caption("Grafik asli dari notebook, bukan grafik simulasi.")
    with st.expander("Classification report per kelas"):
        rows={"CNN":[(.7311,.6222,.6723,450),(.8868,.9379,.9116,451),(.7271,.7933,.7588,450)],
              "MobileNetV2":[(.6996,.7867,.7406,450),(.9397,.9335,.9366,451),(.8010,.7067,.7509,450)]}
        for name,values in rows.items():
            st.markdown("**"+name+"**")
            st.dataframe(pd.DataFrame(values,index=["Kering","Salju baru","Basah"],columns=["Precision","Recall","F1","Support"]),use_container_width=True)


def dataset():
    mast("Dataset & audit","Road Surface Image Dataset with Detailed Annotations · Mendeley Data v3","▧","mint")
    st.link_button("Buka sumber dataset Mendeley ↗","https://data.mendeley.com/datasets/w86hvkrzc5/3")
    for c,k in zip(st.columns(3),("dry","wet","fresh_snow")):
        with c:
            raw(photo_card(k))
            st.metric("Citra bersih", "2.999" if k=="fresh_snow" else "3.000")
            st.button("Coba foto ini",key="data_"+k,use_container_width=True,on_click=go,args=("Analisis foto",k))
    st.subheader("Pembagian data")
    raw('<div class="split"><span>70%</span><span>15%</span><span>15%</span></div>')
    st.caption("6.299 latih · 1.349 validasi · 1.351 uji")
    st.dataframe(pd.DataFrame({"Kelas":["Kering","Basah","Salju baru","Total"],"Latih":[2100,2100,2099,6299],"Validasi":[450,450,449,1349],"Uji":[450,450,451,1351],"Total":[3000,3000,2999,8999]}),hide_index=True,use_container_width=True)
    st.subheader("Audit kualitas data")
    for c,v in zip(st.columns(4),[("Subset awal","9.000","3 kelas","butter","✷"),("Citra rusak","0","Pemeriksaan file","mint","✓"),("Duplikat","1","Dihapus sebelum split","rose","♡"),("Data valid","8.999","Setelah audit","lilac","✦")]):
        with c: stat(*v)
    raw('<div class="note"><b>Audit SHA-256:</b> satu file identik dari kelas salju baru dihapus. Notebook juga mengecek keterbacaan dan tidak adanya overlap filepath antar-split. Hash biner tidak mendeteksi semua gambar mirip atau hasil kompresi ulang.</div>')
    st.caption("Sumber: Tong Zhao dan Yintao Wei · DOI 10.17632/w86hvkrzc5.3 · CC BY 4.0")


def methodology():
    mast("Metodologi","Dari citra mentah sampai perbandingan probabilitas kelas.","≡","yellow")
    steps=[("Pemeriksaan awal","Format, resolusi, tekstur dan pola dokumen."),("Preprocessing","Resize bilinear RGB 160 × 160."),("Inferensi","CNN dan MobileNetV2 tanpa training ulang."),("Hasil","Softmax tiga kelas dan perbandingan skor.")]
    raw('<div class="roadflow">'+''.join(f'<div class="step" style="--delay:{i*.12}s"><i>0{i+1}</i><b>{title}</b><small>{desc}</small></div>' for i,(title,desc) in enumerate(steps))+'</div>')
    st.subheader("Arsitektur model")
    archs=[("CNN dari awal","cnn",["Rescaling [0, 1]","Conv2D 32, 64, 128 + MaxPooling","Conv2D 256 + Global Average Pooling","Dense 128 ReLU + Dropout 0,30","Dense 3 + Softmax"],"421.699 parameter dilatih"),
           ("MobileNetV2","mobile",["Rescaling [−1, 1]","Backbone ImageNet (frozen)","Global Average Pooling","Dropout 0,30","Dense 3 + Softmax"],"3.843 dari 2.261.827 parameter dilatih")]
    for col,(title,kind,nodes,desc) in zip(st.columns(2),archs):
        with col: raw(f'<div class="arch {kind}"><h3>{title}</h3><ul>'+''.join(f'<li>{n}</li>' for n in nodes)+f'</ul><small>{desc}</small></div>')
    st.subheader("Konfigurasi eksperimen")
    st.dataframe(pd.DataFrame([("Ukuran input","160 × 160 RGB"),("Batch size","32"),("Seed","42"),("Optimizer","Adam · LR 0,001"),("Epoch","Maksimum 15 · CNN 15, MobileNetV2 9"),("Early stopping","val_loss · patience 3 · restore best weights"),("Augmentasi","Flip horizontal, rotasi 0,03, zoom 0,10"),("Loss","Sparse categorical cross-entropy")],columns=["Parameter","Nilai"]),hide_index=True,use_container_width=True)
    st.subheader("Penyaring input")
    raw('<div class="note neutral"><b>Validator asli RoadScope:</b> 1.500 referensi data latih; ambang jarak ditentukan dari data validasi. Pemeriksaan pola screenshot, dokumen, citra seragam, warna dan tekstur dilakukan sebelum model. Ini bukan model pengenal objek dan tidak menjamin semua gambar non-jalan ditolak.</div>')
    with st.expander("Bagaimana aplikasi Streamlit bekerja?"):
        st.write("Streamlit menerima file, Python memanggil validator dan resize TensorFlow, lalu memuat dua model Keras dengan cache. Hasil ditampilkan langsung di halaman tanpa API Flask. CSS mengatur tampilan dan animasi.")
    st.button("Lihat dataset",on_click=go,args=("Dataset",))


{"Ringkasan":overview,"Analisis foto":analysis,"Evaluasi model":evaluation,"Dataset":dataset,"Metodologi":methodology}[st.session_state.page]()
raw('<div class="footer-note">RoadScope · Asa Saila Rahma · 202310370311201 · UAP Pembelajaran Mesin 2026</div>')
