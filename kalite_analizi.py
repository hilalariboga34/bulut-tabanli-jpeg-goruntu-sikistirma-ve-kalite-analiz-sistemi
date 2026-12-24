import csv
from pathlib import Path

import cv2
import numpy as np


# 1. Dosya yolları ve deney parametreleri

kaynak = Path("data/reference/referans.png")
sonuclar = Path("results")
fark_klasoru = sonuclar / "fark_haritalari"

kaliteler = (95, 75, 50, 25)

fark_klasoru.mkdir(parents=True, exist_ok=True)


# 2. Referans görüntüyü oku

referans = cv2.imread(str(kaynak), cv2.IMREAD_COLOR)

if referans is None:
    raise SystemExit("Referans goruntu okunamadi.")

referans_boyut = kaynak.stat().st_size
referans_float = referans.astype(np.float64)

satirlar = []

print("=" * 60)
print("JPEG GORUNTU KALITE ANALIZI")
print("=" * 60)

print(f"Referans boyutu: {referans_boyut} bayt")
print(f"Goruntu matrisi: {referans.shape}")

print("=" * 60)


# 3. Her JPEG kalite seviyesini analiz et

for kalite in kaliteler:

    jpeg_yolu = sonuclar / f"referans_q{kalite}.jpg"

    jpeg = cv2.imread(str(jpeg_yolu), cv2.IMREAD_COLOR)

    if jpeg is None:
        raise SystemExit(f"Goruntu okunamadi: {jpeg_yolu}")

    if referans.shape != jpeg.shape:
        raise SystemExit("Goruntu boyutlari eslesmiyor.")

    jpeg_float = jpeg.astype(np.float64)


    # 4. MSE hesapla

    mse = np.mean((referans_float - jpeg_float) ** 2)


    # 5. PSNR hesapla

    if mse == 0:
        psnr = float("inf")
    else:
        psnr = 10 * np.log10((255.0 ** 2) / mse)


    # 6. Dosya boyutu ve sıkıştırma oranı

    jpeg_boyut = jpeg_yolu.stat().st_size

    sikistirma_orani = referans_boyut / jpeg_boyut

    azalma_yuzdesi = (
        1 - jpeg_boyut / referans_boyut
    ) * 100


    # 7. Mutlak piksel fark haritası

    fark = cv2.absdiff(referans, jpeg)


    # 8. Görselleştirme için farkları güçlendir

    guclendirilmis_fark = np.clip(
        fark.astype(np.float64) * 5,
        0,
        255
    ).astype(np.uint8)


    # 9. Fark haritalarını kaydet

    fark_yolu = fark_klasoru / f"fark_q{kalite}.png"

    guclu_yol = (
        fark_klasoru / f"fark_q{kalite}_x5.png"
    )

    if not cv2.imwrite(str(fark_yolu), fark):
        raise SystemExit("Fark haritasi kaydedilemedi.")

    if not cv2.imwrite(str(guclu_yol), guclendirilmis_fark):
        raise SystemExit("Guclendirilmis fark kaydedilemedi.")


    # 10. Sonuçları terminalde göster

    print(f"JPEG Kalitesi : Q{kalite}")
    print(f"Dosya boyutu  : {jpeg_boyut} bayt")
    print(f"MSE           : {mse:.4f}")
    print(f"PSNR          : {psnr:.4f} dB")
    print(f"PNG/JPEG orani: {sikistirma_orani:.2f}:1")
    print(f"Boyut azalmasi: %{azalma_yuzdesi:.2f}")
    print(f"Ilk piksel BGR: {jpeg[0, 0]}")

    print("-" * 60)


    # 11. Sonuçları listeye ekle

    satirlar.append([
        kalite,
        jpeg_boyut,
        round(mse, 4),
        round(psnr, 4),
        round(sikistirma_orani, 4),
        round(azalma_yuzdesi, 4)
    ])


# 12. Deney sonuçlarını CSV dosyasına kaydet

csv_yolu = sonuclar / "kalite_analizi.csv"

with csv_yolu.open(
    "w",
    newline="",
    encoding="utf-8-sig"
) as dosya:

    tablo = csv.writer(dosya)

    tablo.writerow([
        "kalite",
        "boyut_bayt",
        "mse",
        "psnr_db",
        "png_jpeg_orani",
        "boyut_azalma_yuzdesi"
    ])

    tablo.writerows(satirlar)

print("Kalite analizi tamamlandi.")
print(f"CSV dosyasi: {csv_yolu}")
print(f"Fark haritalari: {fark_klasoru}")