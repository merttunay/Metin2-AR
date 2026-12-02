# Geliştirme yol haritası

Hedef teslim 22 Aralık 2026, 23.59 (Türkiye saati). Kutular, mevcut prototipte doğrulanabilen işlevleri gösterir. Bu liste kapsamı planlamak içindir. Final teslim kapsamını, dersin gereksinimleri ve prototipin kararlılığı belirler.

## Prototip ve model hizalama

1. [x] **Kamera ve el takip altyapısı** — OpenCV görüntüsü, tek elde 21 referans noktası ve yerel veri aktarımı.
2. [x] **Orijinal Zehir Kılıcı entegrasyonu** — Yerel GLB ile sahnede görüntüleme ve elin konumunu takip etme. Dağıtım için varlık ayrıca sağlanır.
3. [x] **Dinamik boyutlandırma** — Elin ekrandaki boyutuna göre ölçekleme. Yakın mesafede kadraj testi ve ayar hâlâ gerekli.
4. [ ] **Üç boyutlu bilek rotasyonu** — Bilek ve avuç referans noktalarından yön hesapla, sonucu filtrele.
5. [ ] **Gerçekçi kılıç tutuşu** — Sap pivotunu kalibre et ve farklı bilek açılarını dene.
6. [ ] **Occlusion ve derinlik tahmini** — Parmak maskesini kılıç sapıyla birleştir, yakın mesafedeki örtüşmeyi kontrol et.

## Vakit kaldıkça genişletilebilecek özellikler

7. [ ] **Orijinal +0–+9 eşya parlamaları** — Görsel referans ve kullanım iznine uygun efekt yaklaşımını belirle.
8. [ ] **Hava Kılıcı efekti** — Godot sahnesinde tek bir efekt ile zamanlama ve performansı dene.
9. [ ] **Hareketle skill etkinleştirme** — Bir hareket seç, yanlış tetiklemelere karşı eşik ve bekleme süresi dene.
10. [ ] **Diğer skill efektleri** — İlk efektin tetikleme sistemi oturduktan sonra ek efektleri değerlendir.
11. [ ] **Siyah Çelik Zırh entegrasyonu** — İzinli model ile sahne ve oran denemesi yap.
12. [ ] **Vücut takibi ve zırh giydirme** — Omuz ve gövde referanslarını kullanarak yerleştirme yap.
13. [ ] **Metin2 temalı envanter ve skill paneli** — Ekipman ve aktif efektleri gösterecek arayüzü tasarla.
14. [ ] **Dinamik ışık yansıması** — Kamera görüntüsündeki ışık değişimini 3B materyalle eşleştirmeyi dene.
15. [ ] **Fotoğraf ve video kaydı** — Açık kullanıcı eylemiyle başlatılan yerel kayıt akışı tasarla.
16. [ ] **Özel GLB/GLTF model yükleme** — Dosya seçimi, geçerli model kontrolü ve pivot ayarını planla.
17. [ ] **Sanal Metin taşı** — Sahneye yerleştirilen hedef ile hareket etkileşimini dene.
18. [ ] **İki kişilik PvP modu** — Birden fazla el ya da kişi takibi kararlı olduğunda tasarımı değerlendir.

## Teslim hazırlığı

19. [ ] **Performans optimizasyonu** — Python FPS, Godot FPS ve görüntü gecikmesini ölç. Önce sıkışan aşamayı iyileştir.
20. [ ] **Final sunumu ve dokümantasyon** — Kurulum adımlarını yeni bir ortamda kontrol et. Paylaşıma uygun demo çek ve final sunumunu hazırla.

En az üç ayrı takvim gününe yayılan gerçek geliştirme gönderimleri dersin teslim koşuludur. 2 Aralık 2026 ilk gönderim günüdür. Bu tarihteki dokümantasyon gönderimi aynı gün sayılır. Kalan günler, yapılan gerçek değişikliklerle birlikte GitHub’a gönderilir.
