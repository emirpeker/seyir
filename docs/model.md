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

## Yeniden üretim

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
