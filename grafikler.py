"""Proje klasöründe python grafikler.py ile çalıştırın."""
from decimal import Decimal, ROUND_HALF_UP
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

klasor = Path(__file__).resolve().parent / "results"
with (klasor / "kalite_analizi.csv").open(encoding="utf-8-sig", newline="") as dosya:
    veri = sorted(csv.DictReader(dosya), key=lambda r: int(r["kalite"]))

if not veri:
    raise SystemExit("CSV dosyasında ölçüm bulunamadı.")

etiketler = ["Q" + r["kalite"] for r in veri]
boyut = [int(r["boyut_bayt"]) / 1024 for r in veri]
mse = [float(r["mse"]) for r in veri]
psnr = [float(r["psnr_db"]) for r in veri]

fig, eksenler = plt.subplots(1, 3, figsize=(12, 5))
fig.subplots_adjust(left=.06, right=.98, top=.70, bottom=.22, wspace=.28)
lacivert = "#16334A"
fig.text(.04, .89, "JPEG kalite ayarının dosya boyutuna ve piksel hatasına etkisi",
         fontsize=18, weight="bold", color=lacivert)
fig.text(.04, .815, "Kodak 23   /   768 × 512 piksel   /   Aynı PNG kaynağından bağımsız JPEG kodlamaları",
         fontsize=11, color="#466479")
paneller = [
    ("Dosya boyutu (KiB)", boyut, "#156C83"),
    ("Ortalama karesel hata (MSE)", mse, "#B45330"),
    ("PSNR (dB)", psnr, "#167562"),
]
for ax, (baslik, degerler, renk) in zip(eksenler, paneller):
    cubuklar = ax.bar(etiketler, degerler, color=renk, width=.63)
    ax.bar_label(cubuklar, labels=[str(Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)).replace(".", ",") for v in degerler],
                 padding=4, fontsize=10, color=lacivert)
    ax.set_ylim(0, max(degerler) * 1.2)
    ax.set_title(baslik, fontsize=12, weight="bold", color=lacivert, pad=10)
    ax.grid(axis="y", color="#DCE6EA")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6, colors=lacivert)
    for kenar in ax.spines.values():
        kenar.set_visible(False)

fig.text(.04, .065, "Kaynak: results/kalite_analizi.csv     •     1 KiB = 1.024 bayt     •     Değerler iki ondalık basamağa yuvarlanmıştır.",
         color="#466479", fontsize=10)
cikti = klasor / "JPEG_Kalite_Karsilastirmasi.png"
fig.savefig(cikti, dpi=300)
plt.close(fig)
print(cikti)
