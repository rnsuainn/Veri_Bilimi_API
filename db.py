import os
import sqlite3

VARSAYILAN_DB = os.path.join("data", "kutuphane.db")


def baglanti_al(db_yolu=None):
    """Belirtilen SQLite veritabanına satırları sözlük gibi döndüren bağlantı açar."""
    hedef_yol = db_yolu or os.environ.get("DB_PATH", VARSAYILAN_DB)
    klasor = os.path.dirname(hedef_yol)
    if klasor:
        os.makedirs(klasor, exist_ok=True)

    conn = sqlite3.connect(hedef_yol)
    conn.row_factory = sqlite3.Row
    return conn


def veritabani_baslat(db_yolu=None):
    """schema.sql dosyasını okuyarak tabloyu oluşturur."""
    conn = baglanti_al(db_yolu)
    try:
        with open("schema.sql", "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()