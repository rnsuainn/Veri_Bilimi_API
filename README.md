# Veri Bilimi Kütüphaneleri ve Araçları REST API

Veri bilimi ekosistemindeki kütüphane ve araçları kayıt altına almak, listelemek ve yönetmek için hazırlanmış Flask tabanlı bir REST API'dir. Kayıtlar SQLite veritabanında saklanır.

## Hedef kullanıcı

Veri bilimi öğrencileri, araştırmacıları ve geliştiricileri; kullandıkları kütüphaneleri ve araçları düzenli bir katalogda tutabilir.

## Proje yapısı

```text
.
├── app.py                 # Flask uygulaması ve REST API endpoint'leri
├── db.py                  # SQLite bağlantısı ve şema başlatma yardımcıları
├── schema.sql             # Veritabanı tablo tanımı
├── requirements.txt       # Python bağımlılıkları
├── README.md              # Proje ve API dokümantasyonu
├── AI_NOTLARI.md          # Yapay zekâ prompt kayıt şablonu ve kod notları
├── TEST_NOTLARI.md        # T1–T10 test senaryoları ve sonuçları
└── tests/
    ├── __init__.py
    └── test_api.py        # pytest API testleri
```

Uygulamanın varsayılan veritabanı `data/kutuphane.db` konumunda oluşturulur. `DB_PATH` ortam değişkeni ile varsayılan konum değiştirilebilir. Testler gerçek veritabanından ayrı olarak `tmp_path` altında geçici SQLite dosyaları kullanır.

## Kurulum

Proje kök dizininde aşağıdaki komutları çalıştırın:

```bash
python -m venv .venv
```

Sanal ortamı etkinleştirin:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Bağımlılıkları yükleyin:

```bash
pip install -r requirements.txt
```

## Uygulamayı çalıştırma

Proje kök dizininde:

```bash
python app.py
```

Flask geliştirme sunucusu varsayılan olarak `http://127.0.0.1:5000` adresinde başlar. Uygulama ilk açılışta `schema.sql` dosyasını kullanarak tabloyu oluşturur.

## Testleri çalıştırma

Proje kök dizininde:

```bash
pytest
```

API testleri her test için ayrı bir `tmp_path` veritabanı kullanır; böylece test verileri varsayılan veritabanından yalıtılır.

## Veritabanı şeması

`schema.sql`, `kutuphane` tablosunu oluşturur:

| Alan | Tür | Kısıt / Varsayılan | Açıklama |
|---|---|---|---|
| `id` | INTEGER | Birincil anahtar, otomatik artan | Kayıt kimliği |
| `baslik` | TEXT | `NOT NULL` | Kütüphane veya aracın başlığı |
| `aciklama` | TEXT | `NOT NULL` | Kayıt açıklaması |
| `kategori` | TEXT | `NOT NULL` | Kayıt kategorisi |
| `cikis_yili` | INTEGER | NULL olabilir | Kütüphane veya aracın çıkış yılı |
| `olusturma` | TEXT | `CURRENT_TIMESTAMP` | Kayıt oluşturulma zamanı |

`POST` ve `PUT` isteklerinde `baslik`, `aciklama` ve `kategori` boş olmayan metin olmalıdır. Başlık en fazla 200 karakter olabilir. İsteğe bağlı `cikis_yili`, gönderildiğinde 1970 ile geçerli yıl arasında bir tam sayı olmalıdır.

## REST API

Hata yanıtları JSON biçimindedir: `{"hata": "..."}`. Bozuk JSON ve alan doğrulama hataları `400`, bulunmayan kayıtlar `404` döndürür.

| Yöntem | Yol | Açıklama | Başarı kodu | Hata kodları |
|---|---|---|---|---|
| GET | `/` | API adını, açıklamasını, hedef kullanıcıyı ve endpoint listesini döndürür. | `200` | `500` |
| GET | `/api/kutuphaneler` | Tüm kayıtları dizi olarak döndürür. `?q=metin` başlıkta büyük/küçük harf duyarsız arama yapar; boş `q` tüm kayıtları döndürür. | `200` | `500` |
| GET | `/api/kutuphaneler/<id>` | Belirtilen kaydı döndürür. | `200` | `404`, `500` |
| POST | `/api/kutuphaneler` | JSON gövdesinden yeni kayıt oluşturur. | `201` | `400`, `500` |
| PUT | `/api/kutuphaneler/<id>` | Gönderilen geçerli alanlarla mevcut kaydı kısmi olarak günceller. | `200` | `400`, `404`, `500` |
| DELETE | `/api/kutuphaneler/<id>` | Belirtilen kaydı siler ve boş gövde döndürür. | `204` | `404`, `500` |

Oluşturma örneği:

```json
{
  "baslik": "Pandas",
  "aciklama": "Veri analizi için Python kütüphanesi.",
  "kategori": "Python",
  "cikis_yili": 2008
}
```
