# Seyir · Model ve deney kaydı

Uygulama [özgün Kaggle koşusundaki](https://www.kaggle.com/code/emirpeker/densenet121-ortak-sabit-bolunme/output?scriptVersionId=386860849) **DenseNet121_Ortak_Bolunme/D4/best.pt** dosyasından dönüştürülen ONNX modelini çalıştırır. Kaggle çıktısı özel erişim gerektirir. Uygulama için gerekli dönüştürülmüş ağırlıklar bu depoda bulunur. Modelin 10. eğitim turunda doğrulama Macro-F1 puanı %86,04 oldu.

| Ölçüt | Kaggle · D4 | ONNX · D4 |
|---|---:|---:|
| Test örneği | 2.661 | 2.661 |
| Doğru tahmin | 2.338 | 2.338 |
| Doğruluk | %87,86 | %87,86 |
| Macro-F1 | %85,55 | %85,55 |
| Seçilen epoch | 10 | 10 |

Her iki sütun da tek yönlü 0° testine aittir. ONNX modeli 2.661 görüntünün tamamında Kaggle ile aynı sınıfı seçti. Örneğin 5 numaralı görüntüde gerçek sınıf ve tahmin 0 (Bozulmuş) oldu. Uygulamanın bu sınıfa verdiği softmax puanı %94,56. Kadraj değişikliği ve dört yönün ortalaması farklı sonuç üretebilir. Seçim yalnızca doğrulama Macro-F1 puanına göre yapıldı. [Ağırlıklar ve ölçümler](../models/densenet121_d4.json) dosyasında modelin SHA-256 özeti ve tam ölçümleri bulunur.

## Deney verileri

[Beş mimarinin karşılaştırması](../data/models.csv) grup makalesinin 2, 3 ve 4. tablolarına dayanır. Eğitim bütçeleri mimariler arasında değişir. Sonuçlar tek bir sabit veri ayrımını temsil eder. [Eğitim eğrileri](../data/curves.json) D4 raporundaki grafiklerden yaklaşık olarak çıkarılmıştır.

[Özgün test kayıtları](../data/test_tahminleri.csv) görüntü indeksini, gerçek sınıfı ve D4 tahminini içerir. 323 hata arasında sıkı kollu çubuksuz spiral sınıfından gevşek kollu çubuksuz spirale yapılan 38 atama bulunur. Karışıklık matrisini proje kökünde bu komutla inceleyebilirsiniz.

```bash
python -c "import numpy as np; from study import study; print(np.array(study()['matrix']))"
```

## Kullanıcı fotoğraflarının değerlendirilmesi

Özgün D4, testteki 307 çubuklu spiral örneğinin 276'sını doğru sınıflandırdı. Bu sınıftan 13 örneği gevşek kollu çubuksuz spiral olarak etiketledi. Modelin arayüzde gösterilen softmax puanları, özellikle eğitimden farklı teleskop veya görüntü işleme koşullarında sınıf doğruluğunu ölçmez.

Merkez kadraj Kaggle ön işlemesini uygular. **Tüm fotoğraf** seçeneği en-boy oranını koruyarak görüntüyü 224 × 224 alana sığdırır ve boşluğu siyah doldurur. Yeni yüklemelerde tam fotoğraf ve 0° kullanılır. Galaxy10 DECaLS ve Hubble koleksiyon örnekleri merkez kadrajla açılır.

### Kadraj karşılaştırması

Ana örneklem, 30 çubuklu ve 30 çubuksuz spiralden oluşur. Etiketler [Galaxy Zoo 2'nin Hart ve ark. (2016) tablosundan](https://data.galaxyzoo.org/) alındı. Çubuk için en az 20 oy, disk, spiral ve kenardan görünmeme için en az %80 düzeltilmiş oy payı kullanıldı. Çubuk oy payı çubuklu grupta en az %85, çubuksuz grupta en fazla %15'ti. Özgün Galaxy Zoo 2 örneklerinden, r bandında Petrosian yarıçapı 8–24 yay saniyesi ve Petrosian parlaklığı en fazla 16,5 kadir olan nesneler seed 42 ile seçildi.

Görüntüler [SDSS DR18 SkyServer](https://www.sdss4.org/dr17/imaging/jpg-images-on-skyserver/) ile 592 × 337 piksel olarak hazırlandı. Kısa kenar her galaksinin r bandındaki 90% Petrosian yarıçapının üç katına karşılık gelir. Kare denemesi aynı görüntülerin ortasından 337 × 337 piksel aldı. Altı ek ESA/Hubble fotoğrafında arşivde yayımlanan doğal en-boy oranı kullanıldı. Hubble alt kümesi, önceki NGC 1300 örneği dışarıda bırakılarak ayrı değerlendirildi.

İlk sıradaki sınıf çubuklu için ID 5, çubuksuz için ID 6 veya 7 olduğunda tahmin doğru sayıldı. Diğer sınıflar hata olarak sayıldı.

| Fotoğraflar | Merkez 0° | Tam fotoğraf 0° | Merkez 4 yön ort. | Tam fotoğraf 4 yön ort. |
|---|---:|---:|---:|---:|
| SDSS geniş · çubuklu | 11/30 | 25/30 | 12/30 | 27/30 |
| SDSS geniş · çubuksuz | 27/30 | 29/30 | 29/30 | 29/30 |
| SDSS geniş · toplam | 38/60 | **54/60** | 41/60 | **56/60** |
| SDSS kare · aynı galaksiler | 39/60 | **47/60** | 41/60 | **48/60** |
| ESA/Hubble · ek örnekler | **5/6** | 4/6 | 4/6 | 4/6 |

Tam fotoğraf SDSS'nin geniş görüntülerinde 0°'de 16 hatayı düzeltti. Bu örneklem yüksek oy uyumuna sahip spirallerle sınırlıdır. Başka galaksi tiplerini kapsamaz ve Galaxy10 DECaLS ile nesne düzeyinde örtüşme kontrol edilmedi. Kare sonuçları aynı 60 galaksiyi tekrar kullanır. Hubble alt kümesi altı fotoğraftan oluşur.

[Fotoğraf bazında sonuçlar ve kaynak bağlantıları](kadraj_karsilastirmasi.csv) her koşulun birinci sınıfını, model puanını, özgün görüntü bağlantısını ve dosya özetini içerir. `native` özgün en-boy oranı, `square` aynı SDSS görüntüsünden alınan kare, `avg` dört yön ortalamasıdır.

## Yeniden üretim

### Galaksi kontrolü

Yeni yüklemenin tamamı, tür tahmininden önce ayrı bir ikili sınıflandırıcıdan geçer. Sınıflandırıcı, [ImageNet ağırlıklı MobileNetV3 Small](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_small.html) özellikleri üzerinde eğitilmiş doğrusal bir katmandır. Sonuç sıfırın altındaysa tür tahmini çalıştırılmaz. Galeri görüntüleri kaynakları bilindiği için doğrudan D4 ile değerlendirilir.

Eğitimde 56 galaksi örneği ve 551 galaksi dışı örnek kullanıldı. Galaksiler SDSS, DECaLS ve Hubble kaynaklıdır. Diğer örnekler [CIFAR-10](https://www.cs.toronto.edu/~kriz/cifar.html), [scikit-image örnek fotoğrafları](https://scikit-image.org/docs/stable/api/skimage.data.html), ESA/Hubble gök cisimleri ve üretilen sentetik görüntülerden alındı.

İkinci sürümde MobileNetV3 Small özellikleri donduruldu. Eğitim setine altı düşük yüzey parlaklıklı veya cüce galaksi ve yedi küresel yıldız kümesi eklendi. Doğrusal katman toplam 62 galaksi ve 558 galaksi dışı görüntüyle yeniden eğitildi. Yeni örnekler kaynak grubu olarak ağırlıklandırıldı. Antlia, NGC 6397 ve M15 eğitimde kullanıldığı için bağımsız değerlendirmeye dahil edilmedi.

| Eğitim dışında tutulan görüntüler | İlk sürüm | İkinci sürüm |
|---|---:|---:|
| Doğru geri çevrilen yeni yıldız kümeleri | 2/6 | 5/6 |
| Kabul edilen yeni cüce veya sönük galaksi görüntüleri | 9/9 | 9/9 |
| Önceki testte kabul edilen galaksiler | 27/27 | 27/27 |
| Önceki testte geri çevrilen galaksi dışı görüntüler | 430/431 | 430/431 |

[Terzan 5](https://esahubble.org/images/potw1121a/) ve [Hubble 5 bulutsusu](https://esahubble.org/images/opo9738f/) ikinci sürümde de kontrolden geçti. Karar görüntünün tamamına aittir. Görüntüde birden fazla hedef varsa hangi nesnenin kararı etkilediği belirlenemez. Eğitimde kullanılan üç hata örneği, bağımsız görüntüler ve karışık alanlar [fotoğraf bazında sonuçlarda](galaksi_kontrol_testi.csv) ayrı işaretlenmiştir.

### D4 eğitimi

- ImageNet-1K V1 başlangıç ağırlıkları, sabit seed 42. 12.415 eğitim, 2.660 doğrulama ve 2.661 test kaydı. İndeksler `data/split.npz` içindedir. Eğitim kodu sıralı üç dizinin özetlerini doğrular.
- 256 × 256 RGB, dört kenardan 33 piksel kırpma, 190 × 190 alandan Lanczos ile 224 × 224 boyutuna geçiş ve ImageNet normalizasyonu.
- Eğitimde dört yönden rastgele bir dönüş ve 0,90–1,10 aralığında parlaklık. Batch 32, dropout 0,20, AdamW, gövde ve uç için sırasıyla 0,0001 ve 0,0003 öğrenme oranı, ağırlık azaltma 0,01, etiket yumuşatma 0,05.
- İlk iki epoch özellik çıkarıcı dondurulur. Kalan sekiz epoch boyunca BatchNorm istatistikleri sabit tutulur. Doğrulama Macro-F1 değeri en yüksek ağırlıklar ONNX formatına aktarılır.

## Ağırlıkları kontrol etme

Aşağıdaki komutlar, özgün PyTorch dosyasını ayrı bir klasöre aktarır ve test tahminlerini karşılaştırır. Uygulamanın paketlenmiş modelini değiştirmez. Yalnızca test yapmak için ilk ve son komutu çalıştırın ve son komuttaki `--model` seçeneği ile yolunu kaldırın.

```bash
python -m pip install -r requirements-training.txt
python tools/export_model.py /path/to/D4/best.pt --target runs/check/d4.onnx
python tools/evaluate.py /path/to/Galaxy10_DECals.h5 runs/check --model runs/check/d4.onnx
```

## İsteğe bağlı yeniden eğitim

Ayrı bir eğitim çalıştırmak farklı ağırlıklar ve sonuçlar üretebilir. Tam [Galaxy10_DECals.h5](https://zenodo.org/records/10845026) dosyasını indirin. Her bağımsız eğitim için yeni bir çalışma dizini kullanın. Aynı dizinde tekrar başlatırsanız eğitim son tamamlanmış epoch’tan devam eder.

```bash
python -m pip install -r requirements-training.txt
python tools/train_d4.py /path/to/Galaxy10_DECals.h5 runs/d4
python tools/export_model.py runs/d4/best.pt --target runs/d4/densenet121_d4.onnx
python tools/evaluate.py /path/to/Galaxy10_DECals.h5 runs/d4 --model runs/d4/densenet121_d4.onnx
```

## Testler

```bash
python -m unittest discover -s tests -v
```

Otomatik kontroller veri ayrımını, orijinal D4 test ölçümlerini, ONNX dosyasını, galeri girdilerini, görüntü sınırlarını ve dört yönün ortalamasını kapsar.
