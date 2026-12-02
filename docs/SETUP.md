# macOS kurulum ve çalıştırma

Geliştirme ortamı Apple Silicon macOS, Python 3.13.9 ve Godot 4.7.2. İlk kurulumda GitHub, paketler veya eksik model dosyaları için internet gerekebilir. Hazırlık bittikten sonra uygulama yerel dosyalarla ve loopback bağlantılarıyla çalışır.

## 1. Proje ve Python ortamı

Depoyu zaten indirdiysen mevcut kopyayı kullan. Yeni bir kopya gerekiyorsa GitHub hesabının depoya erişimi olduğundan emin ol.

```bash
git clone https://github.com/merttunay/Metin2-AR.git
cd Metin2-AR
python3.13 --version
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

OpenCV için `opencv-contrib-python` seçildi. MediaPipe bu dağıtımı zaten ister ve uygulamadaki `cv2` çağrıları için yeterlidir. İki OpenCV dağıtımı da `cv2` ad alanını sağladığı için aynı sanal ortama ayrıca `opencv-python` kurma.

Bağımlılıkları çevrimdışı bir Mac’e hazırlamak için aynı mimari ve Python sürümündeki internete bağlı bir Mac’te paketi indir. `wheelhouse/` klasörünü çevrimdışı makineye taşı ve etkin sanal ortamda kur.

```bash
# İnternet erişimli ortam
python -m pip download -r requirements.txt -d wheelhouse

# Çevrimdışı ortam
python -m pip install --no-index --find-links wheelhouse -r requirements.txt
```

## 2. Model dosyaları

| Dosya | Hazırlık |
| --- | --- |
| `models/hand_landmarker.task` | Depodan gelen Google MediaPipe modelini kullan. Dosya eksikse [Google AI Edge Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) sayfasındaki model bölümünden edin ve bu yola yerleştir. |
| `godot/assets/weapons/zehir_kilici.glb` | Mevcut Godot sahnesi bu dosyayı yükler. Kendi kullanma iznin olan GLB dosyasını bu konuma koy. Oyun modelinin ve dokusunun ayrıca dağıtım izni doğrulanmadı. |

Boş bir kurulumda model dizinini `mkdir -p godot/assets/weapons` ile oluşturabilirsin. Godot sahnesi GLB’yi doğrudan referanslar. GLB’nin içe aktarmak için ayrıca ihtiyaç duyduğu harici dokular varsa onları da yerel olarak hazırla. Başka bir GLB denersen dosya adı aynı kalabilir. Model ölçeği, eksen yönü ve sap pivotu farklıysa görünüm değişebilir.

İndirilen el modelini mevcut prototiple eşlemek için `shasum -a 256 models/hand_landmarker.task` çalıştır. Depodaki modelin SHA-256 özeti `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`.

## 3. Uygulamayı çalıştır

1. Godot Project Manager’da **Import** ile `godot/project.godot` dosyasını aç. Yerel GLB içe aktarılana kadar bekle.
2. **Run Project** düğmesine bas. Konsolda `Python baglantisi bekleniyor...` görünür.
3. Terminal’de proje kökünden `source .venv/bin/activate` ve ardından `python main.py` çalıştır.
4. macOS izin isterse Terminal veya IDE’ye kamera erişimi ver. OpenCV penceresinde eli kadraja getir. Godot penceresinde canlı arka planı ve el takibine bağlı modeli kontrol et.
5. OpenCV penceresi odaktayken `D` debug çizimlerini değiştirir, `Q` Python’u kapatır. Godot’u editördeki **Stop** düğmesiyle durdur.

Bir kurulum ekranı gerektiğinde [Godot Project Manager belgeleri](https://docs.godotengine.org/en/stable/tutorials/editor/project_manager.html) kullanılabilir.

## Sorun giderme

| Belirti | Kontrol |
| --- | --- |
| `Kamera acilamadi!` | **Sistem Ayarları → Gizlilik ve Güvenlik → Kamera** altında çalıştırdığın uygulamanın iznini kontrol et. Kamerayı kullanan diğer uygulamaları kapatıp yeniden dene. |
| Godot modeli içe aktaramıyor | GLB yolunu ve dosyanın adını kontrol et. Modeli dizine koyduktan sonra Godot’ta içe aktarmanın tamamlanmasını bekle. |
| Godot’ta arka plan gelmiyor | Godot’un ana sahnesinin çalıştığını, Python’un `main.py` ile başlatıldığını ve TCP 5006 portunun boş olduğunu kontrol et. |
| Arka plan geliyor, kılıç görünmüyor | UDP 5005 portu ve debug penceresinde görünen el noktalarını kontrol et. Model ancak geçerli takip verisi varken görünür. |
| `ModuleNotFoundError` | `which python` çıktısının proje içindeki `.venv/bin/python` olduğunu kontrol et. |
