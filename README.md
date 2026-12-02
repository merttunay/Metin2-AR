# Metin2-AR

Web kamerasından alınan görüntüde tek eli takip eden ve elin konumuna göre bir 3B kılıç modelini Godot sahnesinde hareket ettiren artırılmış gerçeklik prototipi. Mehmet Akif Ersoy Üniversitesi Görüntü İşleme dersi final projesi olarak geliştiriliyor.

![Python 3.13.9](https://img.shields.io/badge/Python-3.13.9-3776AB?logo=python&logoColor=white)
![OpenCV 5.1](https://img.shields.io/badge/OpenCV-5.1-5C3EE8?logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Hand%20Landmarker-009688)
![Godot 4.7](https://img.shields.io/badge/Godot-4.7-478CBF?logo=godotengine&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-262626?logo=apple&logoColor=white)

**Durum** · İlk AR prototipi

**Final teslimi** · 22 Aralık 2026, 23.59 (Türkiye saati)

## Projenin amacı

Klasik Metin2 Türkiye, ekipman ve efekt tasarımı için görsel referans. Hedef, kamera görüntüsünde ekipmanları el ve vücut hareketlerine bağlamak ve hareketlerle yetenek efektlerini tetiklemek. İlk prototip tek el ve tek kılıç üzerinde çalışıyor. Model dosyaları ve bağımlılıklar hazır olduğunda uygulama çevrimdışı çalışır. Kamera kareleri ve el verisi yalnızca bilgisayarın kendi `127.0.0.1` adresinde aktarılır.

## Mevcut özellikler

| Özellik | Prototipteki davranış |
| --- | --- |
| Kamera | OpenCV varsayılan kamerayı açar, görüntüyü yatay çevirir ve Godot’a JPEG kareler gönderir. |
| El takibi | MediaPipe tek elin 21 noktasını çıkarır. NumPy sekiz noktadan avuç merkezini ve iki piksel mesafesinden elin görüntüdeki boyutunu hesaplar. |
| AR sahnesi | Godot canlı görüntüyü arka plana yerleştirir ve yerel Zehir Kılıcı GLB modeli mevcutsa onu avuç merkezine hizalar. |
| Ölçek ve yumuşatma | Model, elin ekranda kapladığı alana göre ölçeklenir. Konum ve ölçek kare süresine göre yumuşatılır. |
| Hata ayıklama | Python penceresi el iskeletini, numaralı noktaları, avuç merkezini ve anlık döngü FPS değerini gösterir. |
| Bağlantı | TCP soketi hata sonrası sonraki karede yeniden açılmaya çalışır. Godot, el kaybolduğunda veya geçerli el verisi 300 ms gelmediğinde modeli gizler. |

## Geliştirilmekte olan özellikler

- Üç boyutlu bilek rotasyonu ve kılıç sapının model pivotuna göre hizalanması.
- Parmakların sapı örtmesi için maskeleme ve derinlik tahmini.
- Eşya geliştirme parlamaları, Hava Kılıcı ve hareketle tetiklenen diğer yetenekler.
- Vücut takibi ve Siyah Çelik Zırh entegrasyonu.

Öncelikler ve finalden bağımsız ek fikirler [yol haritasında](docs/ROADMAP.md).

## Kullanılan teknolojiler

| Teknoloji | Sorumluluk |
| --- | --- |
| Python 3.13.9 | Kamera, el takibi ve yerel veri aktarımı |
| OpenCV | Kamera yakalama, ön işleme, JPEG kodlama ve debug penceresi |
| MediaPipe Hand Landmarker | Tek elin 21 referans noktasını çıkarma |
| NumPy | Avuç merkezi ve el boyutu hesabı |
| Godot 4.7 / GDScript | Kamera arka planı, ekran koordinatlarının 3B sahneye izdüşümü ve model çizimi |

## Sistem mimarisi

```mermaid
flowchart TD
    Camera["Web kamerası"] --> Capture["OpenCV ile kare alma"]
    Capture --> JPEG["JPEG kodlama"]
    Capture --> Hand["MediaPipe ile 21 el noktası"]
    Hand --> Palm["NumPy ile merkez ve boyut hesabı"]
    JPEG -->|TCP 5006| Backdrop["Godot kamera arka planı"]
    Palm -->|UDP 5005| Pose["Godot model konumu ve ölçeği"]
    Backdrop --> View["Birleştirilmiş AR görüntüsü"]
    Pose --> View
```

- **TCP, 5006** · Python, her JPEG karenin önüne 4 baytlık little-endian uzunluk başlığı koyar. Godot gelen baytları tamponlar, tamamlanan kareleri çözer ve arka plan dokusunu günceller.
- **UDP, 5005** · Python, `aktif`, normalize `x` ve `y` ile `boyut` alanlarını JSON olarak gönderir. El yoksa yalnızca `aktif: false` gönderilir. Godot konumu ve ölçeği bu veriden hesaplar.

Paket biçimleri ve kullanılan formüller [teknik mimari belgesinde](docs/ARCHITECTURE.md).

## Proje klasör yapısı

```text
Metin2-AR/
├── main.py                    # Tam prototipin Python giriş noktası
├── main_tracking.py           # Önceki, yalnızca UDP kullanan takip denemesi
├── requirements.txt           # Python paketleri ve sürümleri
├── models/
│   └── hand_landmarker.task    # Google MediaPipe el modeli
├── godot/
│   ├── project.godot
│   ├── main.tscn
│   ├── main.gd
│   └── assets/weapons/        # Yerel GLB yolu, model ayrıca sağlanır
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ROADMAP.md
│   ├── SETUP.md
│   └── images/
└── CHANGELOG.md
```

## macOS kurulumu ve çalıştırma

1. Python 3.13.9 ve Godot 4.7 serisini hazırla. Geliştirme ortamı Apple Silicon macOS ve Godot 4.7.2.
2. Proje kökünde sanal ortamı oluştur ve bağımlılıkları kur.

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

3. `models/hand_landmarker.task` dosyasını kontrol et. Eksikse kurulum kılavuzundaki Google bağlantısından edin.
4. Kullanma iznin olan, Godot’un içe aktarabildiği bir GLB modelini `godot/assets/weapons/zehir_kilici.glb` yoluna yerleştir. Başka bir model kullanılacaksa sap pivotu ve boyutu farklı olabilir.
5. Godot Project Manager’da **Import** ile `godot/project.godot` dosyasını aç ve **Run Project** düğmesiyle sahneyi çalıştır.
6. Sanal ortam açıkken proje kökünde `python main.py` çalıştır. macOS kamera izni isterse Python’u başlattığın Terminal veya IDE’ye izin ver.

Model hazırlığı, çevrimdışı kurulum ve sorun giderme için [kurulum kılavuzunu](docs/SETUP.md) kullan.

### Klavye kontrolleri

| Tuş | Pencere | İşlev |
| --- | --- | --- |
| `D` | OpenCV debug penceresi | El iskeleti ve avuç merkezi çizimlerini açar veya kapatır. FPS yazısı görünmeye devam eder. |
| `Q` | OpenCV debug penceresi | Python döngüsünü durdurur ve kamerayı serbest bırakır. |
| `F5` / `⌘B` | Godot editörü | Ana sahneyi çalıştırır. |

## Ekran görüntüleri

Bu iki kare OpenCV debug penceresindeki gerçek el takibinden, aynı boyutta kırpıldı. Sarı işaretler el noktalarını, yeşil çizgiler el iskeletini, kırmızı işaret avuç merkezini gösteriyor. El kameraya yaklaşınca noktalar arasındaki piksel mesafesi artıyor. Prototip, kılıç ölçeğini hesaplarken bu farkı kullanıyor.

| El kameradan uzakta | El kameraya yakın |
| --- | --- |
| ![Uzak konumda algılanan el noktaları ve avuç merkezi](docs/images/el-takibi-uzak.png) | ![Yakın konumda algılanan el noktaları ve avuç merkezi](docs/images/el-takibi-yakin.png) |

[Diğer demo kareleri için çekim listesi](docs/images/README.md)

## Bilinen sorunlar

- Bilek dönse bile kılıç yönü değişmez. Modelin pivotu sapla örtüşmediğinde kılıç, avuç merkezini takip ederken tutuş kayık görünebilir.
- Boyut hesabı elin iki boyutlu görüntüsüne dayanır. El kameraya yaklaştığında kılıç büyüyüp görüntü alanına sığmayabilir.
- Kamera görüntüsü arka planda kaldığından parmaklar kılıç sapını örtemez.
- TCP görüntüsü ile UDP el konumu için ortak kare numarası veya zaman damgası yoktur. Hızlı harekette görüntü ve model arasında gecikme hissedilebilir.

## Akademik amaç ve telif hakları

Proje, gerçek zamanlı görüntü işleme, el takibi ve 2B kamera görüntüsüyle 3B sahnenin birleştirilmesini inceleyen bir ders çalışmasıdır. Metin2 ve ilgili oyun varlıklarının hakları ilgili hak sahiplerine aittir. Oyun modeli ve dokusunun dağıtım izni doğrulanmadığı için güncel dosya ağacından çıkarıldılar. Yerel prototipte veya yeni kurulumda yalnızca kullanma izni bulunan varlıklar kullanılmalıdır. [Sürüm geçmişi](CHANGELOG.md)
