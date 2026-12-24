import csv
import json
import random
import sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:8000/api/upload-test"
KOK = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("results/kodak24")
TEKRAR = 5


def gonder(dosya, veri):
    istek = Request(URL, data=veri, headers={"Content-Type": "image/jpeg"}, method="POST")
    baslangic = perf_counter_ns()
    with urlopen(istek, timeout=15) as yanit:
        govde = yanit.read()
        bitis = perf_counter_ns()

    if json.loads(govde)["received_bytes"] != len(veri):
        raise SystemExit(f"Bayt sayisi eslesmedi: {dosya}")
    return (bitis - baslangic) / 1_000_000


def csv_yaz(ad, baslik, satirlar):
    with (KOK / ad).open("w", newline="", encoding="utf-8") as cikti:
        tablo = csv.writer(cikti)
        tablo.writerow(baslik)
        tablo.writerows(satirlar)


dosyalar = sorted(
    yol for yol in KOK.rglob("*")
    if yol.is_file() and yol.suffix.lower() in {".jpg", ".jpeg"}
)
if len(dosyalar) != 96:
    raise SystemExit(f"{KOK}: 96 JPEG bekleniyor, {len(dosyalar)} bulundu.")

ornek = dosyalar[0]
gonder(ornek, ornek.read_bytes())

rastgele = random.Random(42)
ham = []
sureler = {dosya: [] for dosya in dosyalar}
boyutlar = {}

for tur in range(1, TEKRAR + 1):
    sira = dosyalar.copy()
    rastgele.shuffle(sira)
    for dosya in sira:
        veri = dosya.read_bytes()
        sure = gonder(dosya, veri)
        sureler[dosya].append(sure)
        boyutlar[dosya] = len(veri)
        ham.append((dosya.relative_to(KOK).as_posix(), tur, len(veri), sure))
    print(f"Tur {tur}/{TEKRAR} tamamlandi.")

csv_yaz("http_ham.csv", ["dosya", "tekrar", "boyut_bayt", "http_ms"], ham)
csv_yaz(
    "http_ozet.csv",
    ["dosya", "boyut_bayt", "tekrar_sayisi", "medyan_http_ms"],
    [
        (dosya.relative_to(KOK).as_posix(), boyutlar[dosya], TEKRAR, median(sureler[dosya]))
        for dosya in dosyalar
    ],
)
print(f"{len(ham)} olcum: {KOK / 'http_ham.csv'}")
print(f"{len(dosyalar)} dosya medyani: {KOK / 'http_ozet.csv'}")