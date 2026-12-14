from contextlib import contextmanager
from datetime import date

from flask import Flask, current_app, jsonify, request
from werkzeug.exceptions import HTTPException

from db import baglanti_al, veritabani_baslat


_KUTUPHANE_ALANLARI = {"baslik", "aciklama", "kategori", "cikis_yili"}


@contextmanager
def _veritabani_baglantisi():
    conn = baglanti_al(current_app.config["DB_YOLU"])
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _hata(mesaj, durum_kodu):
    return jsonify({"hata": mesaj}), durum_kodu


def _json_govdesi_al():
    try:
        govde = request.get_json()
    except HTTPException:
        return None, "Geçersiz JSON."

    if not isinstance(govde, dict):
        return None, "İstek gövdesi JSON nesnesi olmalıdır."
    return govde, None


def _alanlari_dogrula(govde, zorunlu_alanlar=()):
    bilinmeyen_alanlar = set(govde) - _KUTUPHANE_ALANLARI
    if bilinmeyen_alanlar:
        return None, f"Bilinmeyen alan: {', '.join(sorted(bilinmeyen_alanlar))}."

    eksik_alanlar = [alan for alan in zorunlu_alanlar if alan not in govde]
    if eksik_alanlar:
        return None, f"Zorunlu alanlar eksik: {', '.join(eksik_alanlar)}."

    temiz_veri = {}
    for alan in ("baslik", "aciklama", "kategori"):
        if alan not in govde:
            continue
        deger = govde[alan]
        if not isinstance(deger, str) or not deger.strip():
            return None, f"'{alan}' boş olmayan bir metin olmalıdır."
        if alan == "baslik" and len(deger) > 200:
            return None, "'baslik' en fazla 200 karakter olabilir."
        temiz_veri[alan] = deger.strip()

    if "cikis_yili" in govde:
        yil = govde["cikis_yili"]
        if (
            isinstance(yil, bool)
            or not isinstance(yil, int)
            or yil < 1970
            or yil > date.today().year
        ):
            return None, f"'cikis_yili' 1970 ile {date.today().year} arasında bir tam sayı olmalıdır."
        temiz_veri["cikis_yili"] = yil

    return temiz_veri, None


def _kaydi_sozluke_cevir(kayit):
    return dict(kayit)


def uygulama_olustur(db_yolu=None):
    uygulama = Flask(__name__)
    uygulama.config["DB_YOLU"] = db_yolu
    veritabani_baslat(db_yolu)

    @uygulama.errorhandler(HTTPException)
    def http_hatasi(error):
        return _hata(error.description, error.code)

    @uygulama.errorhandler(Exception)
    def beklenmeyen_hata(error):
        current_app.logger.exception("Beklenmeyen uygulama hatası", exc_info=error)
        return _hata("Sunucu hatası.", 500)

    @uygulama.get("/")
    def ana_sayfa():
        return jsonify(
            {
                "api_adi": "Veri Bilimi Kütüphaneleri ve Araçları REST API",
                "aciklama": "Veri bilimi kütüphaneleri ve araçları hakkında kayıtları yöneten REST API.",
                "hedef_kullanici": "Veri bilimi öğrencileri, araştırmacıları ve geliştiricileri.",
                "endpointler": [
                    {
                        "yontem": "GET",
                        "yol": "/",
                        "aciklama": "API bilgilerini ve endpoint listesini döndürür.",
                    },
                    {
                        "yontem": "GET",
                        "yol": "/api/kutuphaneler",
                        "aciklama": "Tüm kütüphane kayıtlarını listeler; q ile başlığa göre arar.",
                    },
                    {
                        "yontem": "GET",
                        "yol": "/api/kutuphaneler/<id>",
                        "aciklama": "Belirtilen kütüphane kaydını döndürür.",
                    },
                    {
                        "yontem": "POST",
                        "yol": "/api/kutuphaneler",
                        "aciklama": "Yeni kütüphane kaydı oluşturur.",
                    },
                    {
                        "yontem": "PUT",
                        "yol": "/api/kutuphaneler/<id>",
                        "aciklama": "Belirtilen kütüphane kaydını günceller.",
                    },
                    {
                        "yontem": "DELETE",
                        "yol": "/api/kutuphaneler/<id>",
                        "aciklama": "Belirtilen kütüphane kaydını siler.",
                    },
                ],
            }
        )

    @uygulama.get("/api/kutuphaneler")
    def kutuphaneleri_listele():
        with _veritabani_baglantisi() as conn:
            kayitlar = conn.execute(
                "SELECT id, baslik, aciklama, kategori, cikis_yili, olusturma "
                "FROM kutuphane ORDER BY id"
            ).fetchall()

        arama = request.args.get("q", "")
        sonuc = [_kaydi_sozluke_cevir(kayit) for kayit in kayitlar]
        if arama:
            arama_kucuk = arama.casefold()
            sonuc = [
                kayit
                for kayit in sonuc
                if arama_kucuk in kayit["baslik"].casefold()
            ]
        return jsonify(sonuc)

    @uygulama.get("/api/kutuphaneler/<int:kayit_id>")
    def kutuphane_getir(kayit_id):
        with _veritabani_baglantisi() as conn:
            kayit = conn.execute(
                "SELECT id, baslik, aciklama, kategori, cikis_yili, olusturma "
                "FROM kutuphane WHERE id = ?",
                (kayit_id,),
            ).fetchone()
        if kayit is None:
            return _hata("Kayıt bulunamadı.", 404)
        return jsonify(_kaydi_sozluke_cevir(kayit))

    @uygulama.post("/api/kutuphaneler")
    def kutuphane_olustur():
        govde, hata = _json_govdesi_al()
        if hata:
            return _hata(hata, 400)
        veri, hata = _alanlari_dogrula(
            govde, ("baslik", "aciklama", "kategori")
        )
        if hata:
            return _hata(hata, 400)

        with _veritabani_baglantisi() as conn:
            imlec = conn.execute(
                "INSERT INTO kutuphane (baslik, aciklama, kategori, cikis_yili) "
                "VALUES (?, ?, ?, ?)",
                (
                    veri["baslik"],
                    veri["aciklama"],
                    veri["kategori"],
                    veri.get("cikis_yili"),
                ),
            )
            kayit = conn.execute(
                "SELECT id, baslik, aciklama, kategori, cikis_yili, olusturma "
                "FROM kutuphane WHERE id = ?",
                (imlec.lastrowid,),
            ).fetchone()
        return jsonify(_kaydi_sozluke_cevir(kayit)), 201

    @uygulama.put("/api/kutuphaneler/<int:kayit_id>")
    def kutuphane_guncelle(kayit_id):
        with _veritabani_baglantisi() as conn:
            mevcut = conn.execute(
                "SELECT id FROM kutuphane WHERE id = ?", (kayit_id,)
            ).fetchone()
        if mevcut is None:
            return _hata("Kayıt bulunamadı.", 404)

        govde, hata = _json_govdesi_al()
        if hata:
            return _hata(hata, 400)
        veri, hata = _alanlari_dogrula(govde)
        if hata:
            return _hata(hata, 400)
        if not veri:
            return _hata("Güncellenecek en az bir alan gönderilmelidir.", 400)

        set_ifadeleri = ", ".join(f"{alan} = ?" for alan in veri)
        with _veritabani_baglantisi() as conn:
            conn.execute(
                f"UPDATE kutuphane SET {set_ifadeleri} WHERE id = ?",
                (*veri.values(), kayit_id),
            )
            kayit = conn.execute(
                "SELECT id, baslik, aciklama, kategori, cikis_yili, olusturma "
                "FROM kutuphane WHERE id = ?",
                (kayit_id,),
            ).fetchone()
        return jsonify(_kaydi_sozluke_cevir(kayit))

    @uygulama.delete("/api/kutuphaneler/<int:kayit_id>")
    def kutuphane_sil(kayit_id):
        with _veritabani_baglantisi() as conn:
            imlec = conn.execute(
                "DELETE FROM kutuphane WHERE id = ?", (kayit_id,)
            )
            if imlec.rowcount == 0:
                return _hata("Kayıt bulunamadı.", 404)
        return "", 204

    return uygulama


app = uygulama_olustur()


if __name__ == "__main__":
    app.run(port=8000)
