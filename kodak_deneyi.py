"""Kodak 24: dört JPEG ayarı. Yerel çıktılar Git dışında kalır."""

import csv
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "reference" / "kodak"
OUT = ROOT / "results" / "kodak24"
JPEG_OUT = OUT / "jpeg"
URL = "https://r0k.us/graphics/kodak/kodak/"
Q = (95, 75, 50, 25)


def indir(ad):
    hedef = DATA / ad
    if hedef.is_file():
        return hedef.read_bytes()

    for deneme in range(3):
        try:
            with urlopen(URL + ad, timeout=40) as yanit:
                veri = yanit.read()
            if not veri.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError("PNG yerine baska bir icerik geldi")
            return veri
        except (URLError, OSError, ValueError) as hata:
            if deneme == 2:
                raise SystemExit(
                    f"{ad}: {hata}. Baglantiyi kontrol edip tekrar calistirin."
                )
            time.sleep(2)


def olc(img, jpeg, png_bayt, jpg_bayt):
    fark = img.astype(np.float64) - jpeg.astype(np.float64)
    mse = float(np.mean(fark ** 2))
    psnr = 10 * np.log10(255 ** 2 / mse) if mse else float("inf")
    return mse, psnr, png_bayt / jpg_bayt, 100 * (1 - jpg_bayt / png_bayt)


def kaydet(ad, baslik, satirlar):
    gecici = OUT / (ad + ".tmp")
    with gecici.open("w", encoding="utf-8-sig", newline="") as dosya:
        tablo = csv.writer(dosya)
        tablo.writerow(baslik)
        tablo.writerows(satirlar)
    gecici.replace(OUT / ad)


def main():
    import cv2

    DATA.mkdir(parents=True, exist_ok=True)
    JPEG_OUT.mkdir(parents=True, exist_ok=True)
    satirlar = []

    for i in range(1, 25):
        ad = f"kodim{i:02d}.png"
        veri = indir(ad)
        img = cv2.imdecode(np.frombuffer(veri, np.uint8), cv2.IMREAD_COLOR)

        if img is None or img.shape[:2] not in ((512, 768), (768, 512)):
            raise SystemExit(f"Gecersiz goruntu: {DATA / ad}. Dosyayi kontrol edin.")

        if not (DATA / ad).exists():
            (DATA / ad).write_bytes(veri)

        h, w = img.shape[:2]

        for q in Q:
            ok, tampon = cv2.imencode(
                ".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q]
            )
            if not ok:
                raise SystemExit(f"Kodlama hatasi: {ad}, Q{q}")

            jpeg = cv2.imdecode(tampon, cv2.IMREAD_COLOR)
            if jpeg is None or jpeg.shape != img.shape:
                raise SystemExit(f"Boyut hatasi: {ad}, Q{q}")

            # HTTP deneyine kalite analizinde kullanılan JPEG baytlarını kaydet.
            jpeg_yolu = JPEG_OUT / f"{Path(ad).stem}_q{q}.jpg"
            jpeg_yolu.write_bytes(tampon.tobytes())

            n = tampon.nbytes
            mse, psnr, oran, azalma = olc(img, jpeg, len(veri), n)
            satirlar.append([ad, q, w, h, len(veri), n, mse, psnr, oran, azalma])

            if i == 23:
                print(f"Kontrol Q{q}: {n} bayt | MSE {mse:.4f} | PSNR {psnr:.4f}")

        print(f"{i:02d}/24 {ad} tamamlandi")

    metrikler = ["jpeg_bayt", "mse", "psnr_db", "png_jpeg_orani", "azalma_yuzde"]
    ozet = []

    for q in Q:
        grup = np.array([r[5:] for r in satirlar if r[1] == q])
        if len(grup) != 24:
            raise SystemExit("Eksik olcum")

        # Her görüntü eşit ağırlıkta. Örnek standart sapma için ddof=1.
        istatistikler = np.column_stack(
            (grup.mean(axis=0), grup.std(axis=0, ddof=1))
        ).ravel()
        ozet.append([q, len(grup), *istatistikler])

    kaydet(
        "olcumler.csv",
        ["dosya", "kalite", "genislik", "yukseklik", "png_bayt"] + metrikler,
        satirlar,
    )
    kaydet(
        "ozet.csv",
        ["kalite", "adet"]
        + [m + ek for m in metrikler for ek in ("_ort", "_ss")],
        ozet,
    )

    print(f"OpenCV {cv2.__version__} | {len(satirlar)} olcum | {OUT}")
    print(f"JPEG ciktilari: {JPEG_OUT}")

    for q, adet, boy, _, mse, _, psnr, ss, *_ in ozet:
        print(f"Q{q}: {boy / 1024:.2f} KiB | MSE {mse:.3f} | PSNR {psnr:.3f} +/- {ss:.3f} dB")


if __name__ == "__main__":
    main()