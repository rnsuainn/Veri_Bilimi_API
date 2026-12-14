# Test Notları

Testler `pytest` ile çalıştırılır. Her test, `tmp_path` üzerinden gerçek uygulama veritabanından ayrı bir SQLite dosyası kullanır. Son doğrulamada `pytest -q tests\test_api.py` komutu 11 test ile başarılı olmuştur. T3 senaryosu eksik ve boş başlık için ayrı ayrı çalıştırılır.

| Test No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Durum (Geçti/Kaldı) | Ekran Görüntüsü Dosya Adı |
|---|---|---|---|---|---|
| T1 | Boş test veritabanına `GET /api/kutuphaneler` | `200` ve boş JSON dizisi `[]` | `200`, `[]` döndü. | Geçti | — (alınmadı) |
| T2 | Geçerli `baslik`, `aciklama`, `kategori` ve `cikis_yili` alanlarıyla `POST /api/kutuphaneler` | `201`; oluşturulan kayıtta `id` ve gönderilen alanlar bulunur. | `201`; kayıt ve `id` döndü. | Geçti | — (alınmadı) |
| T3 | Başlık alanı eksik veya `""` olan POST JSON gövdesi (iki ayrı test) | Her iki istek için `400` ve JSON `{"hata": "..."}` | Her iki durum da `400` ve hata JSON'u döndürdü. | Geçti | — (alınmadı) |
| T4 | `GET /api/kutuphaneler/9999` | `404` ve kayıt bulunamadı hata JSON'u | `404` ve `{"hata": "Kayıt bulunamadı."}` döndü. | Geçti | — (alınmadı) |
| T5 | Kayıt oluşturup `PUT /api/kutuphaneler/<id>` ile `baslik` değerini güncelleme; ardından GET | PUT `200`; sonraki GET yeni başlığı gösterir. | PUT ve GET `200`; değişiklik korundu. | Geçti | — (alınmadı) |
| T6 | Kayıt oluşturup `DELETE /api/kutuphaneler/<id>`; ardından aynı ID için GET | DELETE `204` ve boş gövde; sonraki GET `404` | `204` boş gövde ve ardından `404` döndü. | Geçti | — (alınmadı) |
| T7 | `Scikit-Learn` ve `TensorFlow` kayıtları; `GET /api/kutuphaneler?q=KiT-lE` | `200`; yalnızca `Scikit-Learn` kaydı döner. | `200`; yalnızca eşleşen kayıt döndü. | Geçti | — (alınmadı) |
| T8 | Bir kaydı oluşturup aynı DB dosya yoluyla yeni `uygulama_olustur` örneği başlatma | Yeni uygulamada önceki kayıt okunabilir. | Kayıt yeni uygulamada bulundu. | Geçti | — (alınmadı) |
| T9 | Geçersiz JSON metniyle POST ve `Content-Type: application/json` | `400` ve JSON `{"hata": "..."}` | `400` ve hata JSON'u döndü. | Geçti | — (alınmadı) |
| T10 | `GET /` | `200`; yanıt `api_adi` ve `endpointler` içerir. | `200`; iki alan da yanıtta bulundu. | Geçti | — (alınmadı) |
