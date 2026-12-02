# Sistem mimarisi

[Python giriş noktası](../main.py) kamerayı ve MediaPipe modelini çalıştırır. [Godot ana sahnesi](../godot/main.tscn) ve [GDScript](../godot/main.gd) kamera arka planını ve kılıcı çizer. İki süreç aynı bilgisayarda çalışır. [main_tracking.py](../main_tracking.py), yalnızca UDP kullanan önceki takip denemesidir.

## Kamera ve 21 noktalı el takibi

1. OpenCV, `VideoCapture(0)` ile varsayılan kamerayı açar ve 1280 × 720 piksel ister. Gerçek çözünürlük kameraya bağlıdır. Hesaplar okunan karenin gerçek genişliğini ve yüksekliğini kullanır.
2. Kare yatay çevrilir ve JPEG aktarımına verilir. El takibi için 640 × 360 boyutuna küçültülür ve BGR’den RGB’ye çevrilir.
3. `HandLandmarker`, yerel `models/hand_landmarker.task` dosyasını `VIDEO` modunda çalıştırır. Tek el izler. Algılama, el varlığı ve takip güven eşikleri 0,5’tir. Kareye monoton saatten milisaniye zaman damgası verilir.
4. MediaPipe, bilek (`0`) ve beş parmağın dörder referans noktasıyla 21 konum üretir. Mevcut akış yalnızca normalize `x` ve `y` değerlerini kullanır. Bu değerler kamera karesinin genişlik ve yüksekliğiyle çarpılarak piksel konumlarına çevrilir.

## Avuç merkezi ve dinamik ölçek

| Hesap | Uygulama |
| --- | --- |
| Avuç merkezi | `5, 9, 13, 17, 6, 10, 14, 18` noktalarının piksel konumları `np.mean(..., axis=0)` ile ortalanır. |
| Elin görüntüdeki genişliği | `5` ile `17` arasındaki Öklid uzaklığı. |
| Elin görüntüdeki uzunluğu | `0` ile `9` arasındaki Öklid uzaklığı. |
| UDP koordinatları | Merkezin piksel `x` değeri kare genişliğine, `y` değeri kare yüksekliğine bölünür. |
| UDP `boyut` alanı | Genişlik ve uzunluk uzaklıklarının ortalaması kare yüksekliğine bölünür. |
| Godot model ölçeği | `clampf(boyut * 10.0, 0.3, 2.0)` ile üç eksene aynı ölçek uygulanır. |

Godot, normalize konumu viewport piksel konumuna çevirip `Camera3D.project_position(ekran_konumu, 3.0)` ile sabit bir 3B düzleme taşır. Elin görüntüdeki boyutu yaklaştıkça değişir. Fiziksel derinlik, bilek açısı ve sap konumu için ayrı bir hesap henüz yoktur.

## Yerel aktarım

| Kanal | Uç nokta | Veri |
| --- | --- | --- |
| TCP | `127.0.0.1:5006` | 4 baytlık little-endian işaretsiz JPEG uzunluğu, ardından JPEG baytları. Python JPEG kalite değeri olarak 80 kullanır. |
| UDP | `127.0.0.1:5005` | UTF-8 JSON. El varsa `aktif`, `x`, `y`, `boyut`. El yoksa `{"aktif": false}`. |

Godot iki portu da loopback adresine bağlar. TCP akışı bir kareyi birkaç okumaya bölebileceği veya birkaç kareyi bir okumada getirebileceği için gelen baytlar tamponlanır. Başlık uzunluğu sıfır veya 5.000.000 bayttan büyükse bağlantı kapatılır. Python bir soket hatasında istemcisini kapatır ve sonraki karede yeniden bağlanmayı dener. Godot bağlantı kesilince TCP tamponunu temizleyip yeniden istemci bekler.

UDP kanalında tekrar gönderim yoktur. Godot bekleyen datagramları işler, ayrıştırılamayan JSON’u atlar ve el kaybolduğunda veya son geçerli el verisinden itibaren 300 ms geçtiğinde modeli gizler. TCP ve UDP kanalları ortak kare numarası taşımadığı için bire bir eşleşme garantisi yoktur.

## Kamera ile 3B sahnenin birleştirilmesi

Godot JPEG kareyi `ImageTexture` olarak oluşturur veya günceller. `TextureRect` bu dokuyu ekrana yayar. `CanvasLayer` katmanı `-1` seviyesinde ve `WorldEnvironment` ayarı `BG_CANVAS` modundadır. Kılıç, `Camera3D` ile aynı görüntünün üstünde 3B sahnede çizilir. Canlı görüntü arka plan olarak kaldığından elin kılıç sapını örtmesi için ayrıca maske gerekir.

Konum ve ölçek, her karede `1 - exp(-15 * delta)` katsayısıyla hedefe doğru `lerp` edilir. Model yeniden görünür olduğunda konum ve ölçek önce doğrudan hedefe alınır.

## Debug ve FPS

Python penceresinde `D` ile el iskeleti, nokta numaraları ve avuç merkezi açılıp kapatılır. FPS, iki Python döngüsü arasındaki sürenin tersidir ve debug çizimleri kapalıyken de görünür. JPEG kare, debug çizimleri eklenmeden önce gönderildiği için Godot arka planında iskelet veya FPS yazısı görünmez. Uygulama kamera karelerini diske kaydetmez.
