"""Mevcut deney çıktılarını aynı ölçekte karşılaştırır."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

sonuclar = Path(__file__).resolve().parent / "results"
haritalar = sonuclar / "fark_haritalari"
kaliteler = (95, 75, 50, 25)
basliklar = ("JPEG görüntüsü", "Mutlak piksel farkı", "Güçlendirilmiş fark (×5)")
fig, alanlar = plt.subplots(4, 3, figsize=(12, 11))
fig.subplots_adjust(left=.075, right=.985, top=.90, bottom=.06,
                    hspace=.045, wspace=.025)
renk = "#16334A"
fig.text(.075, .958, "JPEG kalite ayarına göre piksel farkları",
         fontsize=19, weight="bold", color=renk)
for sutun, baslik in enumerate(basliklar):
    alanlar[0, sutun].set_title(baslik, fontsize=13, color=renk, pad=10)

beklenen = None
for satir, q in enumerate(kaliteler):
    yollar = (sonuclar / f"referans_q{q}.jpg",
              haritalar / f"fark_q{q}.png",
              haritalar / f"fark_q{q}_x5.png")
    for sutun, yol in enumerate(yollar):
        if not yol.is_file():
            raise SystemExit(f"Eksik dosya: {yol}")
        ax = alanlar[satir, sutun]
        with Image.open(yol) as resim:
            if beklenen is None:
                beklenen = resim.size
            if resim.size != beklenen:
                raise SystemExit(f"Çözünürlük uyuşmuyor: {yol.name}")
            ax.imshow(resim.convert("RGB"), interpolation="nearest")
        ax.set_axis_off()
        if sutun == 0:
            ax.text(-.055, .5, f"Q{q}", transform=ax.transAxes,
                    ha="right", va="center", weight="bold", color=renk, fontsize=13)

fig.text(.075, .025, "Kodak 23   /   Tüm satırlarda aynı ölçek kullanıldı. ×5 sütunu yalnızca görselleştirme amaçlıdır.",
         fontsize=11, color=renk)
hedef = sonuclar / "JPEG_Fark_Karsilastirmasi.png"
fig.savefig(hedef, dpi=300)
plt.close(fig)
print(hedef)
