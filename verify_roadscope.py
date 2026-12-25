"""Jalankan dengan python -m pdm run python verify_roadscope.py."""
from app import app, ROOT
from PIL import Image, ImageDraw
from io import BytesIO

def request_image(client, buffer, filename):
    return client.post("/predict", data={"image": (buffer,filename)}, content_type="multipart/form-data")

if __name__ == "__main__":
    with app.test_client() as c:
        assert c.get("/").status_code == 200
        assert c.post("/predict").status_code == 400
        assert request_image(c,BytesIO(b"not an image"),"invalid.png").status_code == 400
        white = Image.new("RGB",(500,700),"white")
        d = ImageDraw.Draw(white)
        for i in range(20):
            d.text((25,20+28*i),"Laporan praktikum pembelajaran mesin", fill="black")
        buf = BytesIO();white.save(buf,"PNG");buf.seek(0)
        r=request_image(c,buf,"document.png")
        assert r.status_code==200 and r.json["status"]=="rejected" and not r.json["results"],r.json
        print("PASS: dokumen ditolak sebelum menjalankan model")
        # Reproduksi sederhana tampilan antarmuka bertema gelap.
        screen=Image.new("RGB",(1200,650),"#242424")
        draw=ImageDraw.Draw(screen)
        draw.rectangle((0,0,1200,50),fill="#3b3b3b")
        draw.line((0,50,1199,50),fill="#bbbbbb",width=2)
        draw.line((30,50,30,649),fill="#bbbbbb",width=2)
        for i in range(18):
            draw.text((45,65+i*23),f"Notebook pembelajaran mesin - baris {i+1}",fill="#eeeeee")
        buffer=BytesIO();screen.save(buffer,"PNG");buffer.seek(0)
        r=request_image(c,buffer,"dark_screen.png")
        assert r.status_code==200 and r.json["status"]=="rejected" and not r.json["results"],r.json
        print("PASS: screenshot antarmuka gelap ditolak sebelum menjalankan model")
        for k in ["dry","wet","fresh_snow"]:
            with (ROOT/"static"/"examples"/f"{k}.jpg").open("rb") as fp:
                r=request_image(c,BytesIO(fp.read()),f"{k}.jpg")
            assert r.status_code==200 and r.json["status"]!="rejected",r.json
            assert set(r.json["results"])=={"CNN","MobileNetV2"},r.json
            for model,result in r.json["results"].items():
                assert abs(sum(result["scores"].values())-1)<1e-3
                print(f"{k:12s} | {model:12s} | Prediksi {result['label']} ({result['confidence']:.2%})")
        print("PASS: kedua model dapat melakukan inferensi untuk tiga contoh. Prediksi tidak wajib semuanya benar.")
