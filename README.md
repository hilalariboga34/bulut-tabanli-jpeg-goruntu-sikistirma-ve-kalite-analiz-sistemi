# Bulut Tabanlı JPEG Görüntü Sıkıştırma ve Kalite Analiz Sistemi

> Cloud-Based JPEG Image Compression and Quality Analysis System

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5.1-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-2.5.5-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Development-orange?style=for-the-badge)

## 📌 Proje Hakkında

Bu proje, farklı JPEG sıkıştırma seviyelerinin görüntü kalitesi, dosya boyutu ve ağ üzerinden veri aktarım performansı üzerindeki etkilerini deneysel olarak incelemeyi amaçlamaktadır.

Görüntüler farklı JPEG kalite parametrelerinde sıkıştırılarak orijinal görüntü ile karşılaştırılacak ve meydana gelen bilgi kayıpları sayısal görüntü işleme yöntemleriyle analiz edilecektir.

Projenin ilerleyen aşamalarında sıkıştırılmış görüntülerin bulut ortamında çalışan bir API'ye gönderilmesi, HTTP istek sürelerinin ölçülmesi ve deneysel sonuçların interaktif bir panel üzerinden sunulması hedeflenmektedir.

Bu çalışma, Fırat Üniversitesi Yazılım Mühendisliği Bölümü Sayısal Görüntü İşleme dersi kapsamında geliştirilmektedir.

## 🎯 Projenin Amacı

- JPEG kalite parametresinin dosya boyutuna etkisini incelemek.
- Sıkıştırma kaynaklı görüntü bozulmalarını ölçmek.
- Piksel seviyesindeki bilgi kayıplarını görselleştirmek.
- Görüntü kalitesi ile dosya boyutu arasındaki ilişkiyi analiz etmek.
- Dosya boyutunun HTTP istek süresine etkisini araştırmak.
- Görüntü işleme, ağ iletişimi ve bulut bilişim teknolojilerini bir araya getirmek.

## 🔬 Araştırma Sorusu

Görüntü kalitesini kabul edilebilir seviyede korurken dosya boyutunu ve ağ üzerinden veri aktarım süresini azaltmak için hangi JPEG kalite parametreleri daha uygun sonuçlar vermektedir?

## 🏗️ Hedef Sistem Mimarisi

```mermaid
flowchart TD
    A[Referans Görüntü] --> B[JPEG Sıkıştırma]
    B --> C[Q95]
    B --> D[Q75]
    B --> E[Q50]
    B --> F[Q25]
    C --> G[Görüntü Kalite Analizi]
    D --> G
    E --> G
    F --> G
    A --> G
    G --> H[MSE ve PSNR]
    G --> I[Piksel Fark Haritası]
    G --> J[Dosya Boyutu Analizi]
    B --> K[HTTP İstemcisi]
    K --> L[Cloud API]
    L --> M[HTTP İstek Süresi Ölçümü]
    H --> N[Dashboard]
    I --> N
    J --> N
    M --> N
```

> Bu mimari projenin hedeflenen nihai yapısını göstermektedir. Geliştirme süreci devam etmektedir.

## 🛠️ Teknolojiler

### Mevcut Teknolojiler

| Teknoloji | Sürüm | Kullanım Amacı |
|---|---|---|
| Python | 3.12.7 | Yazılım geliştirme |
| OpenCV | 5.1.0 | Görüntü işleme ve JPEG sıkıştırma |
| NumPy | 2.5.5 | Sayısal hesaplamalar |
| CSV | Python Standard Library | Deneysel verilerin kaydedilmesi |
| Git | - | Sürüm kontrolü |
| GitHub | - | Kaynak kod yönetimi |

### Planlanan Teknolojiler

| Teknoloji | Kullanım Amacı |
|---|---|
| FastAPI | REST API geliştirme |
| Requests | HTTP isteklerinin gerçekleştirilmesi |
| Docker | Konteynerleştirme |
| Google Cloud Run | Önerilen bulut platformu |
| Streamlit | Önerilen kullanıcı arayüzü |
| Plotly | İnteraktif veri görselleştirme |

## 🧪 Deneysel Yöntem

Referans görüntüler, çözünürlükleri sabit tutularak farklı JPEG kalite parametrelerinde sıkıştırılacaktır.

Her sıkıştırma işlemi doğrudan orijinal referans görüntü üzerinden gerçekleştirilecektir. Böylece ardışık sıkıştırma işlemlerinden kaynaklanabilecek ek bilgi kayıplarının önlenmesi amaçlanmaktadır.

### JPEG Kalite Parametreleri

| Kalite Parametresi | Seviye |
|---|---|
| Q95 | Yüksek kalite |
| Q75 | Orta-yüksek kalite |
| Q50 | Orta kalite |
| Q25 | Düşük kalite |

JPEG kalite parametreleri, korunan görüntü bilgisinin yüzdesini ifade etmemektedir. Gerçek görüntü kalitesi sayısal metriklerle değerlendirilecektir.

## 📊 Değerlendirme Metrikleri

### 1. Mean Squared Error (MSE)

Orijinal ve sıkıştırılmış görüntüler arasındaki ortalama karesel hata değerini ifade eder.

$$
MSE = \frac{1}{N}\sum_{i=1}^{N}(I_i-K_i)^2
$$

Düşük MSE değerleri, piksel seviyesinde daha az hata olduğunu gösterir.

### 2. Peak Signal-to-Noise Ratio (PSNR)

Orijinal görüntü ile sıkıştırılmış görüntü arasındaki benzerliği, piksel hatasına dayalı olarak desibel cinsinden değerlendirir.

$$
PSNR = 10\log_{10}\left(\frac{255^2}{MSE}\right)
$$

Yüksek PSNR değerleri genellikle daha düşük piksel hatasına işaret eder.

### 3. Pixel Difference Map

Sıkıştırma sonucunda oluşan piksel farklılıklarının görüntü üzerindeki dağılımını görselleştirir.

$$
D(x,y)=|I(x,y)-K(x,y)|
$$

### 4. Compression Ratio

Referans dosya boyutunun sıkıştırılmış dosya boyutuna oranını ifade eder.

$$
CR=\frac{S_{reference}}{S_{JPEG}}
$$

### 5. File Size Reduction

Referans dosyaya göre elde edilen yüzdesel dosya boyutu azalmasını ifade eder.

$$
Reduction=\left(1-\frac{S_{JPEG}}{S_{reference}}\right)\times100
$$

### 6. HTTP Request Duration

HTTP isteğinin başlatılması ile sunucu yanıtının alınması arasında geçen süreyi ifade eder.

$$
T=T_{end}-T_{start}
$$

Bu ölçüm, ağ gecikmesi ve sunucu işlem süresi gibi faktörleri de içerebilir.

## 📂 Proje Yapısı

| Dosya veya Klasör | Açıklama |
|---|---|
| `jpeg_deneyi.py` | Temel JPEG sıkıştırma deneyi |
| `requirements.txt` | Python bağımlılıkları |
| `data/reference/` | Yerel referans görüntüler |
| `results/` | Deneysel çıktıların saklandığı dizin |
| `.gitignore` | Git hariç tutma kuralları |
| `README.md` | Proje dokümantasyonu |

## 🚀 Kurulum ve Çalıştırma

### 1. Projeyi klonlama

```bash
git clone https://github.com/hilalariboga34/bulut-tabanli-jpeg-goruntu-sikistirma-ve-kalite-analiz-sistemi.git
cd bulut-tabanli-jpeg-goruntu-sikistirma-ve-kalite-analiz-sistemi
```

### 2. Python sanal ortamını oluşturma

Windows CMD:

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
```

### 3. Bağımlılıkları yükleme

```cmd
python -m pip install -r requirements.txt
```

### 4. Referans görüntüyü hazırlama

```cmd
mkdir data\reference
```

Referans görüntü aşağıdaki konuma yerleştirilmelidir.

```text
data/reference/referans.png
```

### 5. JPEG deneyini çalıştırma

```cmd
python jpeg_deneyi.py
```

Başarılı bir çalıştırma sonucunda aşağıdaki dosyaların oluşturulması beklenmektedir.

| Çıktı | Açıklama |
|---|---|
| `referans_q95.jpg` | Q95 JPEG görüntüsü |
| `referans_q75.jpg` | Q75 JPEG görüntüsü |
| `referans_q50.jpg` | Q50 JPEG görüntüsü |
| `referans_q25.jpg` | Q25 JPEG görüntüsü |
| `boyutlar.csv` | Dosya boyutu ölçümleri |

Referans görüntüler ve deney çıktıları yerel ortamda tutulmaktadır.

## 📈 Deneysel Sonuçlar

Deneysel çalışmalar henüz tamamlanmamıştır.

Geliştirme sürecinde elde edilecek gerçek ölçümler, karşılaştırmalı tablolar, grafikler ve görüntü fark haritaları bu bölümde paylaşılacaktır.

## 🗺️ Development Roadmap

### Phase 1 — Project Initialization

- [x] Python geliştirme ortamının hazırlanması
- [x] Sanal ortamın oluşturulması
- [x] OpenCV ve NumPy kurulumu
- [x] Git sürüm kontrolünün yapılandırılması
- [x] Temel proje yapısının oluşturulması

### Phase 2 — Image Processing

- [x] Temel JPEG sıkıştırma kodunun yazılması
- [x] CSV kayıt kodunun oluşturulması
- [ ] Referans görüntülerle deneylerin doğrulanması
- [ ] MSE hesaplaması
- [ ] PSNR hesaplaması
- [ ] Piksel fark haritalarının oluşturulması
- [ ] Sıkıştırma oranı analizi
- [ ] Çoklu görüntü deneyleri

### Phase 3 — Backend and Cloud

- [ ] REST API geliştirme
- [ ] HTTP istemcisi geliştirme
- [ ] Docker entegrasyonu
- [ ] Cloud deployment
- [ ] HTTP performans testleri

### Phase 4 — Visualization and Evaluation

- [ ] Dashboard geliştirme
- [ ] İnteraktif grafiklerin hazırlanması
- [ ] Karşılaştırmalı performans analizi
- [ ] Yazılım testleri
- [ ] Akademik raporun hazırlanması

## 🎓 Akademik Kapsam

- Digital Image Processing
- Image Compression
- Image Quality Assessment
- Computer Networks
- Cloud Computing
- Performance Analysis
- Data Visualization

## 👩‍💻 Geliştirici

**Hilal Gül Arıboğa**

Software Engineering Student
Fırat University

[![GitHub](https://img.shields.io/badge/GitHub-hilalariboga34-181717?style=for-the-badge&logo=github)](https://github.com/hilalariboga34)

---

*This project is currently under active development.*
