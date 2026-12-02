# Değişiklik günlüğü

## 0.1.0 · İlk AR prototipi · 2 Aralık 2026

Bu belge ilk prototipi `0.1.0` olarak adlandırır. İlk Git kaydı `d5dabab` numaralı `Initial commit` kaydıdır. Bu sürüm adı bir Git etiketi veya GitHub Release olarak yayımlanmadı.

### Eklenen özellikler

- OpenCV ile canlı kamera görüntüsü ve MediaPipe ile tek elde 21 noktanın takibi.
- NumPy ile avuç merkezi ve elin görüntüdeki boyutunun hesaplanması.
- Godot sahnesinde kamera görüntüsü üzerine yerel Zehir Kılıcı modelinin yerleştirilmesi.
- Konuma bağlı kılıç hareketi, dinamik ölçek ve hareket yumuşatma.
- OpenCV penceresinde el iskeleti, avuç merkezi ve anlık FPS göstergesi.

### Teknik değişiklikler

- Önceki takip denemesi `main_tracking.py` olarak tutuldu. Tam prototip `main.py` ile başlıyor.
- Kamera kareleri TCP 5006 üzerinden uzunluk başlıklı JPEG, takip verisi UDP 5005 üzerinden JSON gönderiliyor. Her iki kanal da `127.0.0.1` üzerinde.
- TCP soketi hata durumunda kapatılıp sonraki karede yeniden deneniyor. El bulunmazsa veya geçerli el verisi 300 ms boyunca gelmezse model gizleniyor.

### Bilinen eksiklikler

- Bilek rotasyonu, sap pivotu ve parmak örtüşmesi üzerinde çalışılması gerekiyor.
- Model yakın mesafede kadraj dışına taşabiliyor.
- Eşya parlamaları, yetenek efektleri, vücut takibi ve zırh henüz prototipe entegre edilmedi.

### Aynı gün yapılan depo düzenlemesi

- Kurulum, mimari ve yol haritası dokümantasyonu ile bağımlılık listesi eklendi.
- Dağıtım izni doğrulanmamış oyun modeli ve doku, yerel kopyalar korunarak güncel Git takibinden çıkarıldı. İlk commit sonraki dokümantasyon değişikliklerinden önceki durumu gösterir.
