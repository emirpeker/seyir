[![Direkt dene](https://img.shields.io/badge/Direkt%20dene-176A5E?style=for-the-badge&logo=streamlit&logoColor=white)](https://seyir-galaksi.streamlit.app/)

![Seyir · Galaksi analizi](docs/seyir.svg)

Seyir, bir galaksi fotoğrafını görünür biçimine göre on türle karşılaştırır. Kendi fotoğrafınızı yükleyebilir veya Hubble ve Galaxy10 DECaLS koleksiyonlarından 30 örnek üzerinde deneyebilirsiniz.

<p align="center">
<img src="data/hubble/heic0506a.jpg" alt="Girdap Galaksisi" width="23%">
<img src="data/hubble/opo0328a.jpg" alt="Sombrero Galaksisi" width="23%">
<img src="data/hubble/heic0615a.jpg" alt="Anten Galaksileri" width="23%">
<img src="data/hubble/heic0602a.jpg" alt="Fırıldak Galaksisi" width="23%">
</p>

Hubble seçkisi · [Görüntülerin kaynakları ve kullanım koşulları](CREDITS.md)

## Yerel kurulum

Python 3.12 ile test edildi. Proje klasöründe macOS veya Linux terminalinden çalıştırın.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8511
```

Windows kullanıyorsanız sanal ortamı oluşturduktan sonra PowerShell’de `.venv\Scripts\Activate.ps1` komutuyla etkinleştirin. Mac’te `bash Baslat.command` komutu da kullanılabilir. Ardından [yerel uygulamayı](http://127.0.0.1:8511) açın. Terminalde Ctrl+C ile sunucuyu durdurabilirsiniz.

Model pakete dahildir. Kurulumdan sonra analiz için internet bağlantısı, Kaggle hesabı, GPU veya tam veri kümesi gerekmez.

## İlk analiz

1. **Örnekle dene** ile ekrandaki galaksiyi açın veya **Fotoğraf yükle** ile tek kareli bir JPG, PNG ya da WebP seçin. Dosya en fazla 8 MB ve 16 megapiksel olmalıdır. En kısa kenar en az 32 piksel olmalıdır.
2. Yeni yüklemelerde Seyir varsayılan olarak tüm fotoğrafı analiz eder. **Modelin gördüğü** ile bu alanı açın. **Kadraj** aracında **Merkez kadraja dön** seçeneğini kullanabilir veya **Tüm fotoğrafı analiz et** işaretini kaldırarak kendi alanınızı seçebilirsiniz. Her kadraj oturumdaki orijinal görüntüden hazırlanır.
3. İlk üç tahmini inceleyin. **10 türü gör** ile tüm puanları açın. **Ortalama**, dört yöndeki model puanlarını birleştirir. İlk sıradaki tür yöne göre değiştiğinde sonuç ekranında bir uyarı görünür.
4. **Sonucu indir** ile fotoğraflı bir HTML özeti veya tüm açıları içeren CSV alın. HTML dosyası çevrimdışı açılır.
5. **Galaksi rehberi** üzerinden her türün katalogdaki bir örneğini inceleyin. **Kaydedilenler** ile seçtiğiniz koleksiyon fotoğraflarına dönün.

## Puanları yorumlama

Seyir, yeni yüklemeleri bir galaksi kontrolünden geçirir. Kontrolü geçmeyen fotoğrafta **Galaksi doğrulanamadı** mesajı gösterilir. Küçük, sönük veya alışılmadık görünümlü galaksiler de bu uyarıyı alabilir. Tür puanları modelin göreli tercihini gösterir. Yüksek puanlı tahminler de hatalı olabilir. Doğrulanmış katalog etiketleri DECaLS koleksiyonu örneklerinde gösterilir.

Özgün DenseNet121 D4 modelinin ONNX sürümü, 2.661 test görüntüsünün tamamında Kaggle ile aynı sınıfı seçti. Test doğruluğu **%87,86**, Macro-F1 **%85,55**. Bu ölçümler Galaxy10 DECaLS görüntülerinde merkez kadrajla ve 0° yönünde elde edildi. Kullanıcı yüklemelerindeki tam fotoğraf varsayılanını belirlemek için çubuklu ve çubuksuz spiralleri içeren ayrı bir kadraj karşılaştırması yapıldı.

[Model, test kayıtları ve yeniden üretim](docs/model.md)

## Gizlilik

Fotoğraflar analiz için Streamlit sunucusuna gönderilir. Yerel kurulumda sunucu kendi bilgisayarınızdır. Uygulama yüklenen fotoğrafları kalıcı olarak diske yazmaz. Son fotoğraf kadrajı yeniden düzenleyebilmeniz için oturumda kalır. **Fotoğrafı kaldır** ile silebilirsiniz. Koleksiyon yer imleri yalnızca bu tarayıcıda saklanır. HTML özetinde modelin incelediği görüntü bulunur.

## Testler

```bash
python -m unittest discover -s tests -v
```

## Kaynaklar

Marmara Üniversitesi Bilgisayar Mühendisliği · Yapay Sinir Ağları · Grup 2

*Dönüşüm Tabanlı Veri Artırma ile Galaksi Morfolojisinin Derin Öğrenme Modelleriyle Sınıflandırılması* · Talha Yıldız, Emir Peker, Kerem Kaynar, İbrahim Erdem Topcu ve Muhammet Emir Algül.

Görüntülerin kaynakları, katkıda bulunanlar, dönüşümler ve lisans bağlantıları [fotoğraf künyelerinde](CREDITS.md) listelenmiştir.
