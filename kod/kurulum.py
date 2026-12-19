"""Veritabanını kurar: şemayı oluşturur ve isteğe bağlı örnek verileri yükler.

Kullanım (proje kökünden):
    python kod/kurulum.py           # şema + örnek veriler
    python kod/kurulum.py --bos     # yalnızca şema (boş tablolar)

DİKKAT: Tablolar silinip yeniden oluşturulur, mevcut veriler gider.
Aynı işlem phpMyAdmin'den kod/sql/sema.sql ve kod/sql/ornek_veri.sql
dosyaları içe aktarılarak da yapılabilir.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from veritabani import (SQL_KLASORU, VeritabaniHatasi, ayarlari_oku,  # noqa: E402
                        baglanti_ac, sql_dosyasini_calistir)


def main():
    ayarlar = ayarlari_oku()
    dosyalar = ["sema.sql"] if "--bos" in sys.argv[1:] else ["sema.sql", "ornek_veri.sql"]
    try:
        baglanti = baglanti_ac(ayarlar, veritabani_ile=False)   # veritabanı henüz olmayabilir
    except VeritabaniHatasi as hata:
        print(hata)
        sys.exit(1)
    try:
        for dosya in dosyalar:
            sql_dosyasini_calistir(baglanti, os.path.join(SQL_KLASORU, dosya))
            print(f"Çalıştırıldı: sql/{dosya}")
    except VeritabaniHatasi as hata:
        print(hata)
        sys.exit(1)
    finally:
        baglanti.close()
    print(f"Veritabanı hazır: {ayarlar['database']} ({ayarlar['host']}:{ayarlar['port']})")


if __name__ == "__main__":
    main()
