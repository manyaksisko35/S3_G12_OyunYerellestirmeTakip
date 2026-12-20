"""MySQL bağlantısı ve uygulamanın bütün SQL sorguları (VeriTabani sınıfı).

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


def _tarih_sql(sutun):
    """Tarihi aramada GG.AA.YYYY metni olarak kullanır. DATE_FORMAT yerine
    bu yazım seçildi: sorguda % işareti olmasın (sürücü sürümleri %%
    işaretini farklı işliyor)."""
    return (f"CONCAT(LPAD(DAY({sutun}), 2, '0'), '.', "
            f"LPAD(MONTH({sutun}), 2, '0'), '.', YEAR({sutun}))")


def _like(aranan):
    """LIKE için %...% kalıbı; kullanıcının yazdığı % ve _ işaretleri kaçırılır."""
    temiz = aranan.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{temiz}%"


class VeriTabani:
    """Uygulamanın bütün SQL işlemleri bu sınıftadır.

    Sorgular her zaman parametrelidir (%s); kullanıcıdan gelen değer SQL
    metnine eklenmez. SQL'e giren tablo ve sütun adları yalnızca aşağıdaki
    sabit sözlükten gelir.
    """

    # Tablo -> (birincil anahtar, yazılabilir sütunlar). Sütun sırası,
    # model sınıflarının degerler() metodunun döndürdüğü sırayla aynıdır.
    TABLOLAR = {
        "musteri": ("musteri_id", ("firma_adi", "yetkili_ad", "yetkili_soyad", "eposta",
                                   "telefon")),
        "cevirmen": ("cevirmen_id", ("ad", "soyad", "eposta", "telefon", "kaynak_dil",
                                     "hedef_dil", "deneyim_yili", "kelime_ucreti")),
        "proje": ("proje_id", ("oyun_adi", "musteri_id", "kaynak_dil", "hedef_dil",
                               "baslangic_tarihi", "teslim_tarihi", "toplam_kelime",
                               "durum")),
        "gorev": ("gorev_id", ("proje_id", "cevirmen_id", "baslik", "kelime_sayisi",
                               "teslim_tarihi", "durum")),
        "terim": ("terim_id", ("proje_id", "kaynak_terim", "hedef_terim", "aciklama")),
    }

    def __init__(self, ayarlar=None):
        self.ayarlar = ayarlar or ayarlari_oku()
        self.baglanti = baglanti_ac(self.ayarlar)

    # Temel sorgu metotları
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

    # Bütün tablolar için ortak işlemler
    def kaydet(self, kayit):
        """Model nesnesini yazar: yeni kayıtsa INSERT, değilse UPDATE.
        Yeni kaydın id'sini (güncellemede kaydın kendi id'sini) döndürür."""
        anahtar, sutunlar = self.TABLOLAR[kayit.TABLO]
        if kayit.yeni_mi:
            yer_tutucular = ", ".join(["%s"] * len(sutunlar))
            return self.calistir(
                f"INSERT INTO {kayit.TABLO} ({', '.join(sutunlar)}) "
                f"VALUES ({yer_tutucular})", kayit.degerler())
        atamalar = ", ".join(f"{sutun} = %s" for sutun in sutunlar)
        self.calistir(f"UPDATE {kayit.TABLO} SET {atamalar} WHERE {anahtar} = %s",
                      (*kayit.degerler(), kayit.id))
        return kayit.id

    def getir(self, tablo, kayit_id):
        """Kaydı sözlük olarak döndürür; yoksa None."""
        anahtar = self.TABLOLAR[tablo][0]
        return self.tek(f"SELECT * FROM {tablo} WHERE {anahtar} = %s", (kayit_id,))

    def sil(self, tablo, kayit_id):
        anahtar = self.TABLOLAR[tablo][0]
        self.calistir(f"DELETE FROM {tablo} WHERE {anahtar} = %s", (kayit_id,))

    def baska_kayit_var_mi(self, tablo, kosullar, haric_id=None):
        """kosullar ({sütun: değer}) ile eşleşen, haric_id dışında bir kayıt var mı?
        Tekrar eden kayıt kontrolünde kullanılır."""
        anahtar, sutunlar = self.TABLOLAR[tablo]
        if any(sutun not in sutunlar for sutun in kosullar):
            raise KeyError(f"{tablo} tablosunda olmayan sütun: {list(kosullar)}")
        sart = " AND ".join(f"{sutun} = %s" for sutun in kosullar)
        sql = f"SELECT 1 FROM {tablo} WHERE ({sart}) AND {anahtar} <> %s LIMIT 1"
        return bool(self.sorgu(sql, (*kosullar.values(), haric_id or 0)))

    def bagli_kayit_sayisi(self, tablo, sutun, kayit_id):
        """tablo içinde sutun = kayit_id olan satır sayısı (silme kontrolü için)."""
        if sutun not in self.TABLOLAR[tablo][1]:
            raise KeyError(f"{tablo} tablosunda olmayan sütun: {sutun}")
        return int(self.deger(f"SELECT COUNT(*) FROM {tablo} WHERE {sutun} = %s",
                              (kayit_id,)) or 0)

    def _listele(self, secim, arama_ifadesi, sira, aranan=None, kosullar=(),
                 parametreler=()):
        """SELECT + isteğe bağlı arama (LIKE) ve filtre koşullarıyla listeler."""
        kosullar, parametreler = list(kosullar), list(parametreler)
        if aranan and aranan.strip():
            kosullar.append(f"{arama_ifadesi} LIKE %s")
            parametreler.append(_like(aranan))
        sql = secim
        if kosullar:
            sql += " WHERE " + " AND ".join(kosullar)
        return self.sorgu(f"{sql} ORDER BY {sira}", parametreler)

    # Listeler (arayüzdeki tablolar)
    def musteri_listele(self, aranan=None):
        return self._listele(
            "SELECT musteri_id, firma_adi, yetkili_ad, yetkili_soyad, eposta, telefon "
            "FROM musteri",
            "CONCAT_WS(' ', firma_adi, yetkili_ad, yetkili_soyad, eposta, telefon)",
            "musteri_id", aranan)

    def cevirmen_listele(self, aranan=None):
        return self._listele(
            "SELECT cevirmen_id, ad, soyad, eposta, telefon, kaynak_dil, hedef_dil, "
            "deneyim_yili, kelime_ucreti FROM cevirmen",
            "CONCAT_WS(' ', ad, soyad, eposta, telefon, kaynak_dil, hedef_dil, "
            "deneyim_yili)",
            "cevirmen_id", aranan)

    def proje_listele(self, aranan=None):
        return self._listele(
            "SELECT proje_id, oyun_adi, musteri_id, firma_adi, kaynak_dil, hedef_dil, "
            "baslangic_tarihi, teslim_tarihi, toplam_kelime, durum, ilerleme, maliyet "
            "FROM v_proje",
            f"CONCAT_WS(' ', oyun_adi, firma_adi, kaynak_dil, hedef_dil, "
            f"{_tarih_sql('baslangic_tarihi')}, {_tarih_sql('teslim_tarihi')}, "
            f"toplam_kelime, durum)",
            "proje_id", aranan)

    def gorev_listele(self, aranan=None, proje_id=None):
        kosullar, parametreler = [], []
        if proje_id is not None:
            kosullar.append("g.proje_id = %s")
            parametreler.append(proje_id)
        return self._listele(
            "SELECT g.gorev_id, g.proje_id, p.oyun_adi, g.cevirmen_id, "
            "CONCAT(c.ad, ' ', c.soyad), g.baslik, g.kelime_sayisi, g.teslim_tarihi, "
            "g.durum, g.kelime_sayisi * c.kelime_ucreti FROM gorev g "
            "JOIN proje p ON p.proje_id = g.proje_id "
            "JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id",
            f"CONCAT_WS(' ', p.oyun_adi, c.ad, c.soyad, g.baslik, g.kelime_sayisi, "
            f"{_tarih_sql('g.teslim_tarihi')}, g.durum)",
            "g.teslim_tarihi, g.gorev_id", aranan, kosullar, parametreler)

    def terim_listele(self, aranan=None, proje_id=None):
        kosullar, parametreler = [], []
        if proje_id is not None:
            kosullar.append("t.proje_id = %s")
            parametreler.append(proje_id)
        return self._listele(
            "SELECT t.terim_id, t.proje_id, p.oyun_adi, t.kaynak_terim, t.hedef_terim, "
            "COALESCE(t.aciklama, '') FROM terim t JOIN proje p ON p.proje_id = t.proje_id",
            "CONCAT_WS(' ', p.oyun_adi, t.kaynak_terim, t.hedef_terim, t.aciklama)",
            "p.oyun_adi, t.kaynak_terim", aranan, kosullar, parametreler)

    # Açılır listeler için (id, görünen ad)
    def musteri_secenekleri(self):
        return self.sorgu("SELECT musteri_id, firma_adi FROM musteri ORDER BY firma_adi")

    def cevirmen_secenekleri(self):
        return self.sorgu(
            "SELECT cevirmen_id, CONCAT(ad, ' ', soyad, ' (', kaynak_dil, ' → ', "
            "hedef_dil, ')') FROM cevirmen ORDER BY ad, soyad")

    def proje_secenekleri(self):
        return self.sorgu(
            "SELECT proje_id, CONCAT(oyun_adi, ' (', hedef_dil, ')') FROM proje "
            "ORDER BY oyun_adi, hedef_dil")

    # İş kurallarının ihtiyaç duyduğu sorgular
    def uyumsuz_gorev_projesi(self, cevirmen_id, kaynak_dil, hedef_dil):
        """Çevirmenin, dil çifti verilenden farklı olan bir projedeki görevi
        (proje adı ve dilleri); yoksa None."""
        return self.tek(
            "SELECT p.oyun_adi, p.kaynak_dil, p.hedef_dil FROM gorev g "
            "JOIN proje p ON p.proje_id = g.proje_id "
            "WHERE g.cevirmen_id = %s AND (p.kaynak_dil <> %s OR p.hedef_dil <> %s) LIMIT 1",
            (cevirmen_id, kaynak_dil, hedef_dil))

    def proje_gorev_ozeti(self, proje_id, baslangic, teslim, tamamlandi):
        """Projenin görevleri: adet, toplam kelime, tamamlanmamış adet ve
        teslim tarihi [baslangic, teslim] dışında kalan adet."""
        ozet = self.tek(
            "SELECT COUNT(*) AS adet, COALESCE(SUM(kelime_sayisi), 0) AS kelime, "
            "COALESCE(SUM(durum <> %s), 0) AS acik, "
            "COALESCE(SUM(teslim_tarihi NOT BETWEEN %s AND %s), 0) AS disarida "
            "FROM gorev WHERE proje_id = %s",
            (tamamlandi, baslangic, teslim, proje_id))
        return {ad: int(deger) for ad, deger in ozet.items()}

    def dagitilan_kelime(self, proje_id, haric_gorev_id=None):
        """Projenin görevlerine dağıtılmış kelime toplamı (bir görev hariç)."""
        return int(self.deger(
            "SELECT COALESCE(SUM(kelime_sayisi), 0) FROM gorev "
            "WHERE proje_id = %s AND gorev_id <> %s", (proje_id, haric_gorev_id or 0)) or 0)

    def acik_gorev_sayisi(self, cevirmen_id, tamamlandi, haric_gorev_id=None):
        """Çevirmenin tamamlanmamış görev sayısı (bir görev hariç)."""
        return int(self.deger(
            "SELECT COUNT(*) FROM gorev "
            "WHERE cevirmen_id = %s AND durum <> %s AND gorev_id <> %s",
            (cevirmen_id, tamamlandi, haric_gorev_id or 0)) or 0)

    def panel_ozeti(self, devam_ediyor, tamamlandi):
        """(toplam proje, devam eden proje, aktif çevirmen, bekleyen görev)"""
        satir = self.sorgu(
            "SELECT (SELECT COUNT(*) FROM proje), "
            "(SELECT COUNT(*) FROM proje WHERE durum = %s), "
            "(SELECT COUNT(DISTINCT cevirmen_id) FROM gorev WHERE durum <> %s), "
            "(SELECT COUNT(*) FROM gorev WHERE durum <> %s)",
            (devam_ediyor, tamamlandi, tamamlandi))[0]
        return tuple(int(x) for x in satir)

    def yaklasan_gorevler(self, son_tarih, tamamlandi):
        """Tamamlanmamış ve teslim tarihi son_tarih'e kadar olan görevler."""
        return self.sorgu(
            "SELECT g.baslik, p.oyun_adi, CONCAT(c.ad, ' ', c.soyad), g.teslim_tarihi, "
            "g.durum FROM gorev g "
            "JOIN proje p ON p.proje_id = g.proje_id "
            "JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id "
            "WHERE g.durum <> %s AND g.teslim_tarihi <= %s "
            "ORDER BY g.teslim_tarihi, g.gorev_id", (tamamlandi, son_tarih))


    def gecikmis_gorevler(self, bugun, tamamlandi):
        return self.sorgu(
            "SELECT g.baslik, p.oyun_adi, CONCAT(c.ad, ' ', c.soyad), g.teslim_tarihi, "
            "DATEDIFF(%s, g.teslim_tarihi), g.durum FROM gorev g "
            "JOIN proje p ON p.proje_id = g.proje_id "
            "JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id "
            "WHERE g.durum <> %s AND g.teslim_tarihi < %s "
            "ORDER BY g.teslim_tarihi, g.gorev_id", (bugun, tamamlandi, bugun))

    def cevirmen_is_yuku(self, tamamlandi):
        return self.sorgu(
            "SELECT CONCAT(c.ad, ' ', c.soyad), CONCAT(c.kaynak_dil, ' → ', c.hedef_dil), "
            "COUNT(g.gorev_id), COALESCE(SUM(g.kelime_sayisi), 0) FROM cevirmen c "
            "LEFT JOIN gorev g ON g.cevirmen_id = c.cevirmen_id AND g.durum <> %s "
            "GROUP BY c.cevirmen_id, c.ad, c.soyad, c.kaynak_dil, c.hedef_dil "
            "ORDER BY 4 DESC, 1", (tamamlandi,))

    def cevirmen_performansi(self, tamamlandi):
        return self.sorgu(
            "SELECT CONCAT(c.ad, ' ', c.soyad), CONCAT(c.kaynak_dil, ' → ', c.hedef_dil), "
            "COUNT(g.gorev_id), SUM(g.kelime_sayisi) FROM cevirmen c "
            "JOIN gorev g ON g.cevirmen_id = c.cevirmen_id "
            "WHERE g.durum = %s "
            "GROUP BY c.cevirmen_id, c.ad, c.soyad, c.kaynak_dil, c.hedef_dil "
            "ORDER BY 4 DESC, 1", (tamamlandi,))

    def musteri_ozeti(self, devam_ediyor):
        return self.sorgu(
            "SELECT m.firma_adi, COUNT(p.proje_id), COALESCE(SUM(p.durum = %s), 0), "
            "COALESCE(SUM(p.toplam_kelime), 0) FROM musteri m "
            "LEFT JOIN proje p ON p.musteri_id = m.musteri_id "
            "GROUP BY m.musteri_id, m.firma_adi "
            "ORDER BY 4 DESC, 1", (devam_ediyor,))

    def dil_cifti_ozeti(self, iptal):
        return self.sorgu(
            "SELECT CONCAT(kaynak_dil, ' → ', hedef_dil), COUNT(*), SUM(toplam_kelime) "
            "FROM proje WHERE durum <> %s "
            "GROUP BY kaynak_dil, hedef_dil "
            "ORDER BY 3 DESC, 1", (iptal,))

    def dagitilmamis_kelime(self, durumlar):
        yer_tutucular = ", ".join(["%s"] * len(durumlar))
        return self.sorgu(
            "SELECT p.oyun_adi, CONCAT(p.kaynak_dil, ' → ', p.hedef_dil), p.toplam_kelime, "
            "COALESCE(SUM(g.kelime_sayisi), 0), "
            "p.toplam_kelime - COALESCE(SUM(g.kelime_sayisi), 0) FROM proje p "
            "LEFT JOIN gorev g ON g.proje_id = p.proje_id "
            f"WHERE p.durum IN ({yer_tutucular}) "
            "GROUP BY p.proje_id, p.oyun_adi, p.kaynak_dil, p.hedef_dil, p.toplam_kelime "
            "HAVING p.toplam_kelime - COALESCE(SUM(g.kelime_sayisi), 0) > 0 "
            "ORDER BY 5 DESC, 1", tuple(durumlar))

    def bostaki_cevirmenler(self, tamamlandi):
        return self.sorgu(
            "SELECT CONCAT(c.ad, ' ', c.soyad), CONCAT(c.kaynak_dil, ' → ', c.hedef_dil), "
            "c.deneyim_yili, c.eposta FROM cevirmen c "
            "WHERE NOT EXISTS (SELECT 1 FROM gorev g "
            "WHERE g.cevirmen_id = c.cevirmen_id AND g.durum <> %s) "
            "ORDER BY c.deneyim_yili DESC, 1", (tamamlandi,))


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
