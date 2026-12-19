"""MySQL bağlantı katmanı.

Bağlantı bilgileri proje kökündeki db_ayar.ini dosyasından okunur (örnek için
db_ayar.ornek.ini). Dosya yoksa XAMPP varsayılanları kullanılır:
localhost:3306, kullanıcı root, şifresiz, veritabanı oyun_yerellestirme.

MySQL hataları kullanıcıya gösterilebilecek Türkçe mesajlara çevrilir:
bağlantı/sunucu sorunları VeritabaniHatasi, veri kuralı ihlalleri
(tekrar eden kayıt, yabancı anahtar, CHECK) ValueError olarak atılır.
"""
import configparser
import os

import mysql.connector
from mysql.connector import errorcode

# Proje kökü (uygulama/ klasörünün bir üstü)
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AYAR_YOLU = os.path.join(KOK, "db_ayar.ini")
SQL_KLASORU = os.path.join(KOK, "sql")

VARSAYILAN_AYARLAR = {
    "host": "localhost",
    "port": "3306",
    "user": "root",
    "password": "",
    "database": "oyun_yerellestirme",
}

# Sunucunun bilmediği varsayılan karşılaştırma (utf8mb4_0900_ai_ci) MariaDB'de
# hata verdiği için açıkça belirtilir.
KARAKTER_SETI = "utf8mb4"
KARSILASTIRMA = "utf8mb4_unicode_ci"

_CHECK_HATALARI = {3819, 4025}           # MySQL / MariaDB: CHECK ihlali


class VeritabaniHatasi(Exception):
    """Veritabanına bağlanılamadığında veya sunucu hatasında."""


def ayarlari_oku(yol=AYAR_YOLU):
    ayarlar = dict(VARSAYILAN_AYARLAR)
    if os.path.exists(yol):
        okuyucu = configparser.ConfigParser()
        okuyucu.read(yol, encoding="utf-8")
        if okuyucu.has_section("mysql"):
            ayarlar.update(okuyucu["mysql"])
    ayarlar["port"] = int(ayarlar["port"])
    return ayarlar


def hata_cevir(hata):
    """mysql.connector hatasını anlaşılır bir istisnaya çevirir."""
    kod = getattr(hata, "errno", None)
    if kod == errorcode.ER_DUP_ENTRY:
        return ValueError("Bu bilgilerle kayıtlı bir kayıt zaten var.")
    if kod in (errorcode.ER_ROW_IS_REFERENCED, errorcode.ER_ROW_IS_REFERENCED_2):
        return ValueError("Bu kayda bağlı başka kayıtlar olduğu için işlem yapılamaz.")
    if kod in (errorcode.ER_NO_REFERENCED_ROW, errorcode.ER_NO_REFERENCED_ROW_2):
        return ValueError("Seçilen bağlı kayıt bulunamadı; liste yenilenmiş olabilir.")
    if kod in _CHECK_HATALARI:
        return ValueError(f"Veri kuralına aykırı değer: {hata.msg}")
    if kod in (errorcode.ER_DATA_TOO_LONG, errorcode.WARN_DATA_TRUNCATED,
               errorcode.ER_TRUNCATED_WRONG_VALUE_FOR_FIELD):
        return ValueError(f"Geçersiz veya çok uzun değer: {hata.msg}")
    if kod == errorcode.ER_ACCESS_DENIED_ERROR:
        return VeritabaniHatasi("MySQL kullanıcı adı veya şifresi hatalı.\n"
                                "db_ayar.ini dosyasını kontrol edin.")
    if kod == errorcode.ER_BAD_DB_ERROR:
        return VeritabaniHatasi(
            "Veritabanı bulunamadı.\nÖnce kurulumu çalıştırın:\n"
            "python kurulum.py   (veya sql/sema.sql dosyasını içe aktarın)")
    if kod == errorcode.ER_NO_SUCH_TABLE:
        return VeritabaniHatasi(f"Tablo bulunamadı, şema eksik olabilir:\n{hata.msg}\n"
                                "sql/sema.sql dosyasını çalıştırın.")
    if kod in (errorcode.CR_CONN_HOST_ERROR, errorcode.CR_CONNECTION_ERROR,
               errorcode.CR_SERVER_GONE_ERROR, errorcode.CR_SERVER_LOST,
               errorcode.CR_UNKNOWN_HOST):
        return VeritabaniHatasi("MySQL sunucusuna bağlanılamadı.\n"
                                "XAMPP Control Panel'den MySQL'i başlatın.")
    return VeritabaniHatasi(f"Veritabanı hatası: {hata}")


def baglanti_hatasi(hata, ayarlar):
    """Bağlanırken alınan hata. Yetki / veritabanı yok dışındaki her durum
    (sunucu kapalı, port yanlış, bağlantı reddedildi...) sunucuya
    ulaşılamadı demektir; sürücü bunları farklı kodlarla bildirebiliyor."""
    if getattr(hata, "errno", None) in (errorcode.ER_ACCESS_DENIED_ERROR,
                                        errorcode.ER_BAD_DB_ERROR):
        return hata_cevir(hata)
    return VeritabaniHatasi(
        f"MySQL sunucusuna bağlanılamadı ({ayarlar.get('host')}:{ayarlar.get('port')}).\n"
        "XAMPP Control Panel'den MySQL'i başlatın.\n\n"
        f"Ayrıntı: {getattr(hata, 'msg', None) or hata}".strip())


def baglanti_ac(ayarlar=None, veritabani_ile=True):
    ayarlar = dict(ayarlar or ayarlari_oku())
    if not veritabani_ile:
        ayarlar.pop("database", None)
    try:
        return mysql.connector.connect(**ayarlar, charset=KARAKTER_SETI,
                                       collation=KARSILASTIRMA, autocommit=False,
                                       connection_timeout=5)
    except mysql.connector.Error as hata:
        raise baglanti_hatasi(hata, ayarlar) from hata


class MysqlVeritabani:
    def __init__(self, ayarlar=None):
        self.ayarlar = ayarlar or ayarlari_oku()
        self.baglanti = baglanti_ac(self.ayarlar)

    def _hazirla(self):
        """Bağlantı koptuysa (sunucu yeniden başladı vb.) yeniden bağlanır."""
        try:
            self.baglanti.ping(reconnect=True, attempts=2, delay=1)
        except mysql.connector.Error as hata:
            raise baglanti_hatasi(hata, self.ayarlar) from hata

    def _yurut(self, sql, parametreler, sozluk, yazma):
        self._hazirla()
        imlec = self.baglanti.cursor(dictionary=sozluk)
        try:
            imlec.execute(sql, tuple(parametreler))
            if yazma:
                self.baglanti.commit()
                return imlec.lastrowid
            sonuc = imlec.fetchall()
            self.baglanti.commit()       # okuma sonrası en güncel veriyi görmek için
            return sonuc
        except mysql.connector.Error as hata:
            self.baglanti.rollback()
            raise hata_cevir(hata) from hata
        finally:
            imlec.close()

    def sorgu(self, sql, parametreler=()):
        """Satırları tuple listesi olarak döndürür."""
        return self._yurut(sql, parametreler, sozluk=False, yazma=False)

    def tek(self, sql, parametreler=()):
        """İlk satırı sözlük olarak döndürür (yoksa None)."""
        satirlar = self._yurut(sql, parametreler, sozluk=True, yazma=False)
        return satirlar[0] if satirlar else None

    def deger(self, sql, parametreler=()):
        """Tek bir değer döndürür (COUNT, SUM vb.)."""
        satirlar = self.sorgu(sql, parametreler)
        return satirlar[0][0] if satirlar else None

    def calistir(self, sql, parametreler=()):
        """INSERT / UPDATE / DELETE; eklenen satırın id'sini döndürür."""
        return self._yurut(sql, parametreler, sozluk=False, yazma=True)

    def kapat(self):
        try:
            self.baglanti.close()
        except mysql.connector.Error:
            pass


def sql_dosyasini_calistir(baglanti, yol):
    """Bir .sql dosyasındaki komutları sırayla çalıştırır."""
    with open(yol, encoding="utf-8") as dosya:
        komutlar = komutlara_bol(dosya.read())
    imlec = baglanti.cursor()
    try:
        for komut in komutlar:
            imlec.execute(komut)
            if imlec.with_rows:
                imlec.fetchall()
        baglanti.commit()
    except mysql.connector.Error as hata:
        baglanti.rollback()
        raise VeritabaniHatasi(f"{os.path.basename(yol)} çalıştırılamadı:\n{hata}") from hata
    finally:
        imlec.close()


def komutlara_bol(metin):
    """SQL metnini ';' ile böler; tırnak içlerini ve -- yorumlarını dikkate alır."""
    komutlar, parca, tirnak, i = [], [], None, 0
    while i < len(metin):
        karakter = metin[i]
        if tirnak:
            parca.append(karakter)
            if karakter == "\\" and i + 1 < len(metin):
                parca.append(metin[i + 1])
                i += 1
            elif karakter == tirnak:
                tirnak = None
        elif karakter in "'\"`":
            tirnak = karakter
            parca.append(karakter)
        elif metin.startswith("--", i):
            satir_sonu = metin.find("\n", i)
            i = len(metin) if satir_sonu == -1 else satir_sonu
            continue
        elif karakter == ";":
            komut = "".join(parca).strip()
            if komut:
                komutlar.append(komut)
            parca = []
        else:
            parca.append(karakter)
        i += 1
    komut = "".join(parca).strip()
    if komut:
        komutlar.append(komut)
    return komutlar
