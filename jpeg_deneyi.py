import csv
from pathlib import Path

import cv2

kaynak = Path("data/reference/referans.png")
sonuclar = Path("results")
kaliteler = (95, 75, 50, 25)

referans = cv2.imread(str(kaynak), cv2.IMREAD_COLOR)
if referans is None:
    raise SystemExit(f"Referans goruntu okunamadi: {kaynak}")

yukseklik, genislik = referans.shape[:2]
print(f"Referans: {genislik} x {yukseklik} px, {kaynak.stat().st_size} bayt")
sonuclar.mkdir(exist_ok=True)
satirlar = []

for kalite in kaliteler:
    hedef = sonuclar / f"referans_q{kalite}.jpg"
    yazildi = cv2.imwrite(str(hedef), referans, [cv2.IMWRITE_JPEG_QUALITY, kalite])
    if not yazildi:
        raise SystemExit(f"JPEG kaydedilemedi: {hedef}")

    jpeg = cv2.imread(str(hedef), cv2.IMREAD_COLOR)
    if jpeg is None or jpeg.shape != referans.shape:
        raise SystemExit(f"JPEG okunamadi veya boyutlar eslesmedi: {hedef}")

    boyut = hedef.stat().st_size
    satirlar.append((kalite, boyut, genislik, yukseklik))
    print(f"Q{kalite}: {boyut} bayt")

with (sonuclar / "boyutlar.csv").open("w", newline="", encoding="utf-8") as dosya:
    tablo = csv.writer(dosya)
    tablo.writerow(["kalite", "boyut_bayt", "genislik_px", "yukseklik_px"])
    tablo.writerows(satirlar)