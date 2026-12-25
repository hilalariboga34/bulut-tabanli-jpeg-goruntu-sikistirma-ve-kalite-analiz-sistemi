# Bulut Tabanlı JPEG Görüntü Sıkıştırma ve Kalite Analiz Sistemi

*Cloud-Based JPEG Image Compression and Quality Analysis System*
## Canlı Demo

[JPEG Analiz Panelini Aç](https://jpeg-analysis-1005273320139.europe-west1.run.app/)

Bir PNG veya JPEG yükleyin ve **Analiz et** düğmesine basın.
Panel, 95, 75, 50 ve 25 JPEG kalite ayarı için dosya boyutunu,
MSE ve PSNR değerlerini, sıkıştırılmış görüntüyü ve fark haritasını gösterir.

**HTTP testini başlat** düğmesi her kalite ayarı için beş HTTP isteği
gönderir ve ölçülen sürelerin medyanını gösterir.

Uygulama Docker ile paketlenmiş ve Google Cloud Run üzerinde yayımlanmıştır.
Canlı demoyu denemek için kendi görselinizi yükleyebilirsiniz.

JPEG kalite ayarı düşürüldüğünde dosya ne kadar küçülür ve görüntüdeki piksel değerleri ne kadar değişir? Bu çalışma, Kodak veri setindeki 24 görüntünün her birini dört kalite ayarında kodlayarak bu soruyu inceler.

**Proje durumu** — Yerel görüntü işleme ve istatistiksel analiz tamamlandı. Bulut API’si, HTTP istek süresi ölçümleri ve kullanıcı paneli planlama aşamasında.

## Bulgular

**Q95**, denenen dört ayar içinde 24 görüntünün tamamında 35 dB PSNR eşiğini karşılayan tek ayar oldu. **Q75** ile ortalama JPEG boyutu Q95’e göre yaklaşık %59,68 azaldı. Aynı eşiği karşılayan görüntü sayısı 24’ten 11’e düştü.

| Ayar | Ortalama JPEG (KiB) | Ortalama MSE | PSNR (dB), ortalama ± SS | PNG’ye göre ortalama boyut azalması | PSNR ≥ 35 dB |
|---|---:|---:|---:|---:|---:|
| Q95 | 162,81 | 5,942 | 40,560 ± 1,217 | %74,27 | 24/24 |
| Q75 | 65,64 | 25,120 | 34,522 ± 1,854 | %89,70 | 11/24 |
| Q50 | 43,47 | 44,020 | 32,174 ± 2,035 | %93,18 | 1/24 |
| Q25 | 28,21 | 74,529 | 29,893 ± 2,033 | %95,57 | 0/24 |

Her satır 24 görüntünün sonuçlarını özetler. SS, görüntüler arasındaki örnek standart sapmadır. 1 KiB = 1.024 bayt. Boyut azalması, her görüntünün kendi PNG dosyasına göre ayrı ayrı hesaplanıp ortalanır.

35 dB, bu çalışmada seçilen örnek bir karşılaştırma eşiğidir. Algılanan kalite görüntü içeriğine ve kullanım amacına göre değişir. Kodak 23, Q50’de 35,0753 dB ile eşiği geçen tek görüntüdür. Bu örnek, tek bir fotoğraftan hareketle bütün veri seti için ayar seçmenin sınırlılığını gösterir.

## Deney tasarımı

- Her PNG, özgün çözünürlüğü korunarak Q95, Q75, Q50 ve Q25 ayarlarında ayrı ayrı JPEG’e kodlanır. Toplam 96 görüntü ve kalite eşleşmesi elde edilir.
- OpenCV ile yeniden çözülen JPEG’in pikselleri, referansın aynı konumdaki üç renk kanalıyla karşılaştırılır. Çıkarma öncesinde değerler float64 türüne dönüştürülür.
- **MSE** tüm renk bileşenlerindeki farkların karelerinin ortalamasıdır. Düşük değer daha az piksel hatası gösterir.
- **PSNR** her görüntü için ayrı hesaplanır. 8 bitlik kanallar için formül aşağıdadır. MSE sıfırsa PSNR sonsuz kabul edilir.

$$
\mathrm{PSNR}=10\log_{10}\left(\frac{255^2}{\mathrm{MSE}}\right)
$$

- **Fark haritası** her renk kanalındaki mutlak piksel farkını gösterir. Kodak 23 için hazırlanan ×5 görsellerinde değerler 255 ile sınırlandırılır. Bu güçlendirme ölçümleri etkilemez.
- **PNG/JPEG oranı** referans PNG dosyasının bayt cinsinden boyutunun JPEG boyutuna bölümüdür. Karşılaştırmanın başlangıç noktası diskteki PNG dosyasıdır.

## Windows CMD ile çalıştırma

Deney ortamı Python 3.12.7, OpenCV 5.1.0, NumPy 2.5.5 ve Matplotlib 3.11.2 içerir. Pillow, arşivdeki görüntüleri kontrol etmek ve karşılaştırma görselini oluşturmak için kullanılır.

### 1. Yeni kurulum

Mevcut bir yerel kopyanız varsa proje klasöründe sanal ortamı etkinleştirerek devam edin. İlk kurulum için Git ve Python 3.12 gerekir.

```cmd
git clone https://github.com/hilalariboga34/bulut-tabanli-jpeg-goruntu-sikistirma-ve-kalite-analiz-sistemi.git
cd bulut-tabanli-jpeg-goruntu-sikistirma-ve-kalite-analiz-sistemi
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if not exist data\reference mkdir data\reference
```

### 2. Referans görüntü ve veri seti

İlk çalıştırmada [Kodak 23 sayfasındaki](https://r0k.us/graphics/kodak/kodim23.html) PNG görüntüsünü özgün haliyle `data\reference\referans.png` olarak kaydedin. Bu dosya, arşivden alınan 23. görüntünün piksellerini doğrulamak için gereklidir. Dosya zaten mevcutsa koruyun.

```cmd
python kodak_hazirla.py
```

Hazırlık betiği Windows curl.exe ile [alternatif Kodak arşivini](https://github.com/MohamedBakrAli/Kodak-Lossless-True-Color-Image-Suite) indirir. 24 PNG’nin okunabilirliğini ve çözünürlüğünü kontrol eder. Kodak 23’ü yerel referansla piksel düzeyinde karşılaştırır. Doğrulanan dosyaları `data/reference/kodak/` klasörüne yazar.

### 3. Kodak 23 üzerinde tek görüntü deneyi

```cmd
python jpeg_deneyi.py
python kalite_analizi.py
python grafikler.py
python gorsel_karsilastirma.py
```

Bu sıra, önce dört JPEG dosyasını, ardından kalite ölçümlerini, grafikleri ve fark haritalarını oluşturur.

### 4. Tüm veri seti ve doğrulama

```cmd
python kodak_deneyi.py
python kodak_grafikleri.py
```

Toplu deney JPEG verisini bellekte üretir. Grafik betiği 96 benzersiz eşleşmeyi, MSE ile PSNR arasındaki matematiksel tutarlılığı ve boyut, MSE, PSNR özetlerini kontrol eder. Her ayarda 35 dB eşiğine ulaşan görüntü sayısını terminale yazdırır.

## Yerel çıktılar

| Dosya veya klasör | İçerik |
|---|---|
| `results/boyutlar.csv` | Kodak 23 JPEG boyutları ve çözünürlükleri |
| `results/kalite_analizi.csv` | Kodak 23 için hata, kalite ve boyut ölçümleri |
| `results/fark_haritalari/` | Dört mutlak fark haritası ve dört ×5 görseli |
| `results/JPEG_Kalite_Karsilastirmasi.png` | Kodak 23 kalite grafikleri |
| `results/JPEG_Fark_Karsilastirmasi.png` | JPEG ve fark haritalarının görsel karşılaştırması |
| `results/kodak24/olcumler.csv` | 96 ayrı ölçüm |
| `results/kodak24/ozet.csv` | Kalite seviyelerine göre ortalama ve örnek standart sapma |
| `results/kodak24/Kodak24_Kalite_Analizi.png` | Veri seti grafikleri ve PSNR hata çubukları |

Referans görüntüler, deney çıktıları, sanal ortam ve yerel kimlik bilgileri Git dışında tutulur.

## Planlanan ağ ve bulut deneyleri

1. FastAPI ile JPEG kabul eden bir uç nokta oluşturmak ve yerel ortamda test etmek.
2. Uygulamayı konteyner olarak paketleyip uzak sunucuya dağıtmak.
3. Aynı görüntüleri farklı JPEG ayarlarında göndererek HTTP istek sürelerini tekrarlı ölçmek.
4. Görüntü kalitesi, dosya boyutu ve süre sonuçlarını bir panelde karşılaştırmak.

HTTP istek süresi, gönderim başlangıcından yanıtın alınmasına kadar geçen süreyi kapsayacak. Mevcut dosya boyutu ölçümleri ağ hızını veya gecikmeyi ölçmez.

## Veri kaynağı ve geliştirici

[Kodak Lossless True Color Image Suite](https://r0k.us/graphics/kodak/) · [Kullanılan GitHub arşivi](https://github.com/MohamedBakrAli/Kodak-Lossless-True-Color-Image-Suite)

**[Hilal Gül Arıboğa](https://github.com/hilalariboga34)** · Fırat Üniversitesi, Yazılım Mühendisliği · Sayısal Görüntü İşleme
