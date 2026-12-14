# Yapay Zekâ Kullanım Notları

Bu dosyayı her yapay zekâ destekli çalışma için kopyalayıp doldurun. Promptun tam metnini, yanıtın kısa özetini ve yanıtı nasıl kullandığınızı kaydedin.

## Prompt Kaydı Şablonu

### Tarih

`[YYYY-AA-GG]`

### Kullanılan Araç

GitHub Copilot

### Amaç

`[Bu prompt ile gerçekleştirilmek istenen amaç]`

### Promptun Tam Metni

> `[Promptu değiştirmeden buraya yapıştırın.]`

### Alınan Yanıtın Özeti

`[Yanıtın kısa özeti]`

### Kabul/Değiştirme Gerekçesi

`[Yanıtın hangi bölümlerinin kabul edildiği, değiştirildiği veya neden kullanılmadığı]`

---

## Kod Açıklaması 1: `POST /api/kutuphaneler`

`kutuphane_olustur` route fonksiyonu önce `_json_govdesi_al` ile HTTP isteğinin JSON gövdesini alır. Gövde bozuksa veya bir JSON nesnesi değilse `400` ve `{"hata": "..."}` yanıtı döndürür. Ardından `_alanlari_dogrula`, `baslik`, `aciklama` ve `kategori` alanlarının bulunmasını; metin ve boş olmayan değerler olmasını denetler. Başlık uzunluğu 200 karakterle, gönderilmişse `cikis_yili` ise 1970 ile geçerli yıl arasında bir tam sayıyla sınırlıdır.

Doğrulamadan geçen değerler, SQLite bağlantısı kullanılarak parametreli `INSERT` sorgusuyla `kutuphane` tablosuna eklenir. `lastrowid` ile yeni kimlik alınır, yeni kayıt tekrar okunup JSON olarak `201 Created` durum koduyla döndürülür. Parametreler sorgu metninden ayrı aktarıldığından kullanıcı girdisi SQL sorgusuna doğrudan birleştirilmez.

## Kod Açıklaması 2: `veri_dogrula` doğrulaması ve SQL sorgusu

Mevcut `app.py` dosyasında `veri_dogrula` adında bir fonksiyon bulunmuyor. İstenen doğrulamaya karşılık gelen fonksiyon `_alanlari_dogrula` adını taşıyor. Fonksiyon izin verilen alanları kontrol eder, POST için zorunlu alanların eksikliğini bulur, `baslik`, `aciklama` ve `kategori` değerlerinin boş olmayan metin olmasını doğrular. `baslik` 200 karakteri aşamaz. `cikis_yili` gönderilmişse `bool` değerini tam sayı gibi kabul etmeden, 1970 ile geçerli yıl arasında bir tam sayı olmasını şart koşar. Başarılı durumda temizlenmiş değerleri, hata durumunda açıklama metnini döndürür.

Bu doğrulama fonksiyonu SQL çalıştırmaz. Oluşturma işleminin SQL'i `kutuphane_olustur` içinde yer alır:

```sql
INSERT INTO kutuphane (baslik, aciklama, kategori, cikis_yili)
VALUES (?, ?, ?, ?)
```

`?` yer tutucularına değerler ayrı parametreler olarak verilir; böylece SQL metni kullanıcı girdisiyle birleştirilmez. INSERT sonrasında oluşturulan kayıt, `lastrowid` ile elde edilen `id` üzerinden SELECT sorgusuyla okunur.
