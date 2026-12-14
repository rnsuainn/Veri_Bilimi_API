import pytest

from app import uygulama_olustur


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "kutuphane_test.db"


@pytest.fixture
def app(database_path):
    uygulama = uygulama_olustur(db_yolu=str(database_path))
    uygulama.config.update(TESTING=True)
    return uygulama


@pytest.fixture
def client(app):
    return app.test_client()


def _gecerli_kutuphane(baslik="Pandas"):
    return {
        "baslik": baslik,
        "aciklama": "Veri bilimi için araç.",
        "kategori": "Python",
        "cikis_yili": 2008,
    }


def _kayit_olustur(client, baslik="Pandas"):
    return client.post(
        "/api/kutuphaneler", json=_gecerli_kutuphane(baslik=baslik)
    )


def test_t1_kutuphaneler_bosken_bos_liste_doner(client):
    yanit = client.get("/api/kutuphaneler")

    assert yanit.status_code == 200
    assert yanit.get_json() == []


def test_t2_gecerli_kutuphane_olusturulur(client):
    yanit = _kayit_olustur(client)

    assert yanit.status_code == 201
    assert yanit.is_json
    kayit = yanit.get_json()
    assert kayit["id"] > 0
    assert kayit["baslik"] == "Pandas"
    assert kayit["aciklama"] == "Veri bilimi için araç."
    assert kayit["kategori"] == "Python"
    assert kayit["cikis_yili"] == 2008


def test_t3_baslik_eksik_oldugunda_json_400_doner(client):
    yanit = client.post(
        "/api/kutuphaneler",
        json={"aciklama": "Açıklama", "kategori": "Python"},
    )

    assert yanit.status_code == 400
    assert yanit.is_json
    assert isinstance(yanit.get_json().get("hata"), str)


def test_t3_baslik_bos_oldugunda_json_400_doner(client):
    yanit = client.post(
        "/api/kutuphaneler",
        json={"baslik": "", "aciklama": "Açıklama", "kategori": "Python"},
    )

    assert yanit.status_code == 400
    assert yanit.is_json
    assert isinstance(yanit.get_json().get("hata"), str)


def test_t4_bulunmayan_kayit_404_doner(client):
    yanit = client.get("/api/kutuphaneler/9999")

    assert yanit.status_code == 404
    assert yanit.is_json
    assert yanit.get_json() == {"hata": "Kayıt bulunamadı."}


def test_t5_put_guncellemesi_sonraki_get_isteginde_gorunur(client):
    olusturma_yaniti = _kayit_olustur(client)
    kayit_id = olusturma_yaniti.get_json()["id"]

    guncelleme_yaniti = client.put(
        f"/api/kutuphaneler/{kayit_id}", json={"baslik": "NumPy"}
    )
    sonraki_get = client.get(f"/api/kutuphaneler/{kayit_id}")

    assert guncelleme_yaniti.status_code == 200
    assert guncelleme_yaniti.get_json()["baslik"] == "NumPy"
    assert sonraki_get.status_code == 200
    assert sonraki_get.get_json()["baslik"] == "NumPy"


def test_t6_delete_kaydi_siler(client):
    olusturma_yaniti = _kayit_olustur(client)
    kayit_id = olusturma_yaniti.get_json()["id"]

    silme_yaniti = client.delete(f"/api/kutuphaneler/{kayit_id}")
    sonraki_get = client.get(f"/api/kutuphaneler/{kayit_id}")

    assert silme_yaniti.status_code == 204
    assert silme_yaniti.data == b""
    assert sonraki_get.status_code == 404


def test_t7_baslik_arama_buyuk_kucuk_harf_duyarsizdir(client):
    _kayit_olustur(client, "Scikit-Learn")
    _kayit_olustur(client, "TensorFlow")

    yanit = client.get("/api/kutuphaneler?q=KiT-lE")

    assert yanit.status_code == 200
    kayitlar = yanit.get_json()
    assert len(kayitlar) == 1
    assert kayitlar[0]["baslik"] == "Scikit-Learn"


def test_t8_ayni_veritabaniyla_yeni_uygulamada_kayit_korunur(
    client, database_path
):
    olusturulan = _kayit_olustur(client, "SciPy").get_json()

    yeni_uygulama = uygulama_olustur(db_yolu=str(database_path))
    yeni_istemci = yeni_uygulama.test_client()
    yanit = yeni_istemci.get(f"/api/kutuphaneler/{olusturulan['id']}")

    assert yanit.status_code == 200
    assert yanit.get_json()["baslik"] == "SciPy"


def test_t9_bozuk_json_400_doner(client):
    yanit = client.post(
        "/api/kutuphaneler",
        data='{"baslik": ',
        content_type="application/json",
    )

    assert yanit.status_code == 400
    assert yanit.is_json
    assert isinstance(yanit.get_json().get("hata"), str)


def test_t10_ana_sayfa_api_adi_ve_endpointleri_dondurur(client):
    yanit = client.get("/")

    assert yanit.status_code == 200
    assert yanit.is_json
    govde = yanit.get_json()
    assert govde["api_adi"]
    assert isinstance(govde["endpointler"], list)
    assert govde["endpointler"]
