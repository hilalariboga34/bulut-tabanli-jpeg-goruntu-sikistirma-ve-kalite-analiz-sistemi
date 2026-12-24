"""Kodak 24 ölçümlerini denetler, ortalamaları ve PSNR dağılımını çizer."""
import csv
from pathlib import Path
from statistics import mean, stdev
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "results" / "kodak24"
Q = (25, 50, 75, 95)

def oku(ad):
    with (OUT / ad).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def dogrula():
    rows = oku("olcumler.csv")
    beklenen = {(f"kodim{i:02d}.png", q) for i in range(1,25) for q in Q}
    if len(rows) != 96 or {(r["dosya"], int(r["kalite"])) for r in rows} != beklenen:
        raise ValueError("Eksik veya tekrarlanan goruntu-kalite cifti.")
    ozet = oku("ozet.csv")
    if len(ozet) != 4 or {int(r["kalite"]) for r in ozet} != set(Q):
        raise ValueError("Ozet kalite satirlari hatali.")
    sonuc = []
    for q in Q:
        grup = [r for r in rows if int(r["kalite"]) == q]
        o = next(r for r in ozet if int(r["kalite"]) == q)
        if int(o["adet"]) != 24:
            raise ValueError(f"Q{q} adet hatasi")
        for r in grup:
            m = float(r["mse"])
            if m <= 0 or not math.isclose(10*math.log10(255**2/m), float(r["psnr_db"]), abs_tol=1e-6):
                raise ValueError(f"PSNR uyusmazligi: {r['dosya']} Q{q}")
        for key in ("jpeg_bayt","mse","psnr_db"):
            values = [float(r[key]) for r in grup]
            for ek, fn in (("_ort",mean),("_ss",stdev)):
                if not math.isclose(fn(values), float(o[key+ek]), abs_tol=1e-6):
                    raise ValueError(f"Ozet uyusmazligi: Q{q} {key}{ek}")
        sonuc.append((float(o["jpeg_bayt_ort"])/1024,float(o["mse_ort"]),
                      float(o["psnr_db_ort"]),float(o["psnr_db_ss"])))
        sayi = sum(float(r["psnr_db"]) >= 35 for r in grup)
        print(f"Q{q}: PSNR >= 35 dB olan goruntu sayisi {sayi}/24")
    print("96 benzersiz olcum ve ozet istatistikleri dogrulandi.")
    return sonuc

def ciz(sonuc):
    fig, axes = plt.subplots(1,3,figsize=(13,5.3))
    fig.subplots_adjust(left=.055,right=.98,top=.71,bottom=.21,wspace=.3)
    ink="#173450"
    fig.text(.036,.887,"JPEG kalite ayarı dosya boyutunu ve piksel hatasını nasıl etkiledi?",size=18,weight="bold",color=ink)
    fig.text(.036,.812,"Kodak 24   /   24 kaynak görüntü   /   Görüntü başına dört JPEG ayarı   /   96 ölçüm",size=12,color="#406076")
    for j,(baslik,renk) in enumerate([("Ortalama dosya boyutu (KiB)","#116881"),("Ortalama karesel hata (MSE)","#B3502A"),("Ortalama PSNR (dB)","#007464")]):
        ax=axes[j]
        vals=[r[j] for r in sonuc]
        ss=[r[3] if j==2 else 0 for r in sonuc]
        ax.bar(range(4),vals,color=renk,width=.64)
        if j==2:
            ax.errorbar(range(4),vals,yerr=ss,fmt="none",capsize=5,color=ink,lw=1.6)
        top=max(v+s for v,s in zip(vals,ss))
        for i,(v,s) in enumerate(zip(vals,ss)):
            ax.text(i,v+s+top*.035,f"{v:.2f}".replace(".",","),ha="center",fontsize=10,color=ink)
        ax.set_xticks(range(4),[f"Q{q}" for q in Q])
        ax.set_ylim(0,top*1.2)
        ax.set_title(baslik,fontsize=12,color=ink,weight="bold",pad=10)
        ax.set_axisbelow(True)
        ax.grid(axis="y",color="#DEE6EC")
        ax.tick_params(length=0,pad=5,colors=ink)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.text(.036,.062,"Her sütun 24 görüntünün ortalamasıdır. PSNR üzerindeki çizgiler ±1 örnek standart sapmayı gösterir.  1 KiB = 1.024 bayt.",size=10.5,color=ink)
    hedef=OUT/"Kodak24_Kalite_Analizi.png"
    fig.savefig(hedef,dpi=300)
    plt.close(fig)
    print(hedef)

if __name__=="__main__":
    ciz(dogrula())
