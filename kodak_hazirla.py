"""Kodak PNG dosyalarını indir, doğrula ve mevcut deneyin klasörüne koy."""
import re
import subprocess
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from tempfile import TemporaryDirectory
from io import BytesIO
from PIL import Image

BASE = Path(__file__).resolve().parent / "data" / "reference"
URL = "https://codeload.github.com/MohamedBakrAli/Kodak-Lossless-True-Color-Image-Suite/zip/refs/heads/master"


def hazirla(arsiv, klasor):
    dosyalar = {}
    with ZipFile(arsiv) as zip_dosya:
        for bilgi in zip_dosya.infolist():
            es = re.fullmatch(r"(?:kodim)?(\d{1,2})\.png", bilgi.filename.split("/")[-1], re.I)
            if not es or not 1 <= int(es[1]) <= 24:
                continue
            i = int(es[1])
            if bilgi.file_size > 5000000 or i in dosyalar:
                raise ValueError(f"Beklenmeyen dosya: {bilgi.filename}")
            veri = zip_dosya.read(bilgi)
            with Image.open(BytesIO(veri)) as img:
                if img.format != "PNG" or img.size not in [(768,512),(512,768)]:
                    raise ValueError(f"Format veya boyut hatasi: {bilgi.filename}")
                img.load()
                if i == 23:
                    with Image.open(klasor / "referans.png") as ref:
                        if img.size != ref.size or img.convert("RGB").tobytes() != ref.convert("RGB").tobytes():
                            raise ValueError("Kodak 23 pikselleri yerel referansla uyusmuyor.")
            dosyalar[i] = veri
    eksik = sorted(set(range(1,25)) - dosyalar.keys())
    if eksik:
        raise ValueError(f"Arsivde eksik goruntuler: {eksik}")
    hedef = klasor / "kodak"
    hedef.mkdir(exist_ok=True, parents=True)
    yollar = {hedef / f"kodim{i:02d}.png": v for i,v in dosyalar.items()}
    for yol, veri in yollar.items():
        if yol.exists() and yol.read_bytes() != veri:
            raise ValueError(f"Mevcut farkli dosya korunuyor: {yol}")
    for yol, veri in yollar.items():
        if not yol.exists():
            with yol.open("xb") as f:
                f.write(veri)
    print("24/24 PNG dogrulandi. Kodak 23 pikselleri eslesiyor.")
    print(hedef)


if __name__ == "__main__":
    try:
        with TemporaryDirectory() as tmp:
            arsiv = Path(tmp) / "kodak.zip"
            print("GitHub arsivi indiriliyor...", flush=True)
            subprocess.run(["curl.exe", "-fL", "--retry", "2", "--max-time", "180",
                            "-o", str(arsiv), URL], check=True)
            hazirla(arsiv, BASE)
    except (OSError, ValueError, BadZipFile, subprocess.CalledProcessError) as hata:
        raise SystemExit(f"Hazirlik tamamlanamadi: {hata}")
