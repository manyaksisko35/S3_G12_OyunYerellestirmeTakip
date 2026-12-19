"""İş kuralları: arayüzün çağırdığı tüm metotlar burada.

Veriler MySQL'de tutulur (şema: sql/sema.sql). Arayüze dönen satırlar
tuple'dır; sırası ekranların beklediği sıradır. Tarihler `date` olarak döner.

Alanlar önce Python'da doğrulanır (anlaşılır mesajlar için); tablolardaki
UNIQUE / FOREIGN KEY / CHECK kısıtları ise ikinci bir güvence sağlar.
Kurala aykırı her durumda kullanıcıya gösterilecek mesajla ValueError atılır.
"""
from datetime import date, timedelta

from uygulama import dogrulama as d
from uygulama.sabitler import DILLER, GOREV_DURUMLARI, PROJE_DURUMLARI
from uygulama.veritabani import MysqlVeritabani

TAMAMLANDI = "Tamamlandı"
YAKLASAN_GUN = 14            # panelde gösterilecek teslim aralığı (gün)

# Tablo adı -> birincil anahtar sütunu (yalnızca bu sabit adlar SQL'e girer)
ANAHTARLAR = {"musteri": "musteri_id", "cevirmen": "cevirmen_id",
              "proje": "proje_id", "gorev": "gorev_id", "terim": "terim_id"}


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


class Servis:
    def __init__(self, db=None):
        self.db = db or MysqlVeritabani()

    # Ortak yardımcılar
    def _kayit(self, tablo, kayit_id, alan):
        """Seçilen kaydı sözlük olarak döndürür; yoksa anlaşılır bir hata verir."""
        d.kayit_secimi(kayit_id, alan)
        kayit = self.db.tek(f"SELECT * FROM {tablo} WHERE {ANAHTARLAR[tablo]} = %s",
                            (kayit_id,))
        if kayit is None:
            raise ValueError(f"Seçilen {alan.lower()} bulunamadı; liste yenilenmiş olabilir.")
        return kayit

    def _var_mi(self, tablo, kosul, parametreler, haric_id, mesaj):
        """Koşula uyan başka bir kayıt varsa hata verir (tekrar kontrolü)."""
        sql = (f"SELECT 1 FROM {tablo} WHERE ({kosul}) "
               f"AND {ANAHTARLAR[tablo]} <> %s LIMIT 1")
        if self.db.sorgu(sql, (*parametreler, haric_id or 0)):
            raise ValueError(mesaj)

    def _sayi(self, sql, parametreler):
        return int(self.db.deger(sql, parametreler) or 0)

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
        return self.db.sorgu(f"{sql} ORDER BY {sira}", parametreler)

    # Müşteri
    _MUSTERI_SECIM = ("SELECT musteri_id, firma_adi, yetkili_ad, yetkili_soyad, "
                      "eposta, telefon FROM musteri")
    _MUSTERI_ARAMA = "CONCAT_WS(' ', firma_adi, yetkili_ad, yetkili_soyad, eposta, telefon)"

    def _musteri_dogrula(self, firma, ad, soyad, eposta, telefon, haric_id=None):
        alanlar = (
            d.metin_alani(firma, "Firma Adı", en_az=2, en_cok=100),
            d.isim(ad, "Yetkili Adı"),
            d.isim(soyad, "Yetkili Soyadı"),
            d.eposta(eposta),
            d.telefon(telefon),
        )
        self._var_mi("musteri", "firma_adi = %s", (alanlar[0],), haric_id,
                     "Bu firma adıyla kayıtlı bir müşteri zaten var.")
        self._var_mi("musteri", "eposta = %s", (alanlar[3],), haric_id,
                     "Bu e-posta adresi başka bir müşteriye ait.")
        return alanlar

    def musteri_listele(self):
        return self._listele(self._MUSTERI_SECIM, self._MUSTERI_ARAMA, "musteri_id")

    def musteri_ara(self, aranan):
        return self._listele(self._MUSTERI_SECIM, self._MUSTERI_ARAMA, "musteri_id", aranan)

    def musteri_ekle(self, firma, ad, soyad, eposta, telefon):
        alanlar = self._musteri_dogrula(firma, ad, soyad, eposta, telefon)
        return self.db.calistir(
            "INSERT INTO musteri (firma_adi, yetkili_ad, yetkili_soyad, eposta, telefon) "
            "VALUES (%s, %s, %s, %s, %s)", alanlar)

    def musteri_guncelle(self, kayit_id, firma, ad, soyad, eposta, telefon):
        self._kayit("musteri", kayit_id, "Müşteri")
        alanlar = self._musteri_dogrula(firma, ad, soyad, eposta, telefon, kayit_id)
        self.db.calistir(
            "UPDATE musteri SET firma_adi = %s, yetkili_ad = %s, yetkili_soyad = %s, "
            "eposta = %s, telefon = %s WHERE musteri_id = %s", (*alanlar, kayit_id))

    def musteri_sil(self, kayit_id):
        self._kayit("musteri", kayit_id, "Müşteri")
        adet = self._sayi("SELECT COUNT(*) FROM proje WHERE musteri_id = %s", (kayit_id,))
        if adet:
            raise ValueError(f"Bu müşteriye ait {adet} proje var. "
                             "Önce projeleri silin veya başka müşteriye aktarın.")
        self.db.calistir("DELETE FROM musteri WHERE musteri_id = %s", (kayit_id,))

    def musteri_secenekleri(self):
        return self.db.sorgu("SELECT musteri_id, firma_adi FROM musteri ORDER BY firma_adi")

    # Çevirmen
    _CEVIRMEN_SECIM = ("SELECT cevirmen_id, ad, soyad, eposta, telefon, kaynak_dil, "
                       "hedef_dil, deneyim_yili FROM cevirmen")
    _CEVIRMEN_ARAMA = ("CONCAT_WS(' ', ad, soyad, eposta, telefon, kaynak_dil, "
                       "hedef_dil, deneyim_yili)")

    def _cevirmen_dogrula(self, ad, soyad, eposta, telefon, kaynak, hedef,
                          deneyim, haric_id=None):
        ad = d.isim(ad, "Ad")
        soyad = d.isim(soyad, "Soyad")
        eposta = d.eposta(eposta)
        telefon = d.telefon(telefon)
        kaynak, hedef = d.dil_cifti(kaynak, hedef, DILLER)
        deneyim = d.tam_sayi(deneyim, "Deneyim Yılı", en_az=0, en_cok=60)
        self._var_mi("cevirmen", "eposta = %s", (eposta,), haric_id,
                     "Bu e-posta adresi başka bir çevirmene ait.")
        return ad, soyad, eposta, telefon, kaynak, hedef, deneyim

    def cevirmen_listele(self):
        return self._listele(self._CEVIRMEN_SECIM, self._CEVIRMEN_ARAMA, "cevirmen_id")

    def cevirmen_ara(self, aranan):
        return self._listele(self._CEVIRMEN_SECIM, self._CEVIRMEN_ARAMA, "cevirmen_id",
                             aranan)

    def cevirmen_ekle(self, ad, soyad, eposta, telefon, kaynak, hedef, deneyim):
        alanlar = self._cevirmen_dogrula(ad, soyad, eposta, telefon, kaynak, hedef, deneyim)
        return self.db.calistir(
            "INSERT INTO cevirmen (ad, soyad, eposta, telefon, kaynak_dil, hedef_dil, "
            "deneyim_yili) VALUES (%s, %s, %s, %s, %s, %s, %s)", alanlar)

    def cevirmen_guncelle(self, kayit_id, ad, soyad, eposta, telefon, kaynak,
                          hedef, deneyim):
        self._kayit("cevirmen", kayit_id, "Çevirmen")
        alanlar = self._cevirmen_dogrula(ad, soyad, eposta, telefon, kaynak, hedef,
                                         deneyim, kayit_id)
        # Atanmış görevlerin projeleriyle dil çifti uyumu korunmalı
        uyumsuz = self.db.tek(
            "SELECT p.oyun_adi, p.kaynak_dil, p.hedef_dil FROM gorev g "
            "JOIN proje p ON p.proje_id = g.proje_id "
            "WHERE g.cevirmen_id = %s AND (p.kaynak_dil <> %s OR p.hedef_dil <> %s) LIMIT 1",
            (kayit_id, alanlar[4], alanlar[5]))
        if uyumsuz:
            raise ValueError(
                "Çevirmenin dil çifti, atandığı görevlerin projeleriyle uyuşmuyor "
                f"(ör. '{uyumsuz['oyun_adi']}': {uyumsuz['kaynak_dil']} → "
                f"{uyumsuz['hedef_dil']}).")
        self.db.calistir(
            "UPDATE cevirmen SET ad = %s, soyad = %s, eposta = %s, telefon = %s, "
            "kaynak_dil = %s, hedef_dil = %s, deneyim_yili = %s WHERE cevirmen_id = %s",
            (*alanlar, kayit_id))

    def cevirmen_sil(self, kayit_id):
        self._kayit("cevirmen", kayit_id, "Çevirmen")
        adet = self._sayi("SELECT COUNT(*) FROM gorev WHERE cevirmen_id = %s", (kayit_id,))
        if adet:
            raise ValueError(f"Bu çevirmene atanmış {adet} görev var. "
                             "Önce görevleri silin veya başka çevirmene atayın.")
        self.db.calistir("DELETE FROM cevirmen WHERE cevirmen_id = %s", (kayit_id,))

    def cevirmen_secenekleri(self):
        return self.db.sorgu(
            "SELECT cevirmen_id, CONCAT(ad, ' ', soyad, ' (', kaynak_dil, ' → ', "
            "hedef_dil, ')') FROM cevirmen ORDER BY ad, soyad")

    # Proje
    _PROJE_SECIM = ("SELECT proje_id, oyun_adi, musteri_id, firma_adi, kaynak_dil, "
                    "hedef_dil, baslangic_tarihi, teslim_tarihi, toplam_kelime, durum, "
                    "ilerleme FROM v_proje")
    _PROJE_ARAMA = (f"CONCAT_WS(' ', oyun_adi, firma_adi, kaynak_dil, hedef_dil, "
                    f"{_tarih_sql('baslangic_tarihi')}, "
                    f"{_tarih_sql('teslim_tarihi')}, toplam_kelime, durum)")

    def _proje_dogrula(self, oyun, musteri_id, kaynak, hedef, baslangic, teslim,
                       kelime, durum, haric_id=None):
        oyun = d.metin_alani(oyun, "Oyun Adı", en_az=1, en_cok=100)
        self._kayit("musteri", musteri_id, "Müşteri")
        kaynak, hedef = d.dil_cifti(kaynak, hedef, DILLER)
        baslangic = d.tarih(baslangic, "Başlangıç Tarihi")
        teslim = d.tarih(teslim, "Teslim Tarihi")
        if teslim < baslangic:
            raise ValueError("Teslim tarihi başlangıç tarihinden önce olamaz.")
        kelime = d.tam_sayi(kelime, "Toplam Kelime Sayısı", en_az=1, en_cok=10_000_000)
        durum = d.secim(durum, "Durum", PROJE_DURUMLARI)
        self._var_mi("proje",
                     "musteri_id = %s AND oyun_adi = %s AND kaynak_dil = %s AND hedef_dil = %s",
                     (musteri_id, oyun, kaynak, hedef), haric_id,
                     "Bu müşteri için aynı oyun ve dil çiftiyle bir proje zaten var.")
        return oyun, musteri_id, kaynak, hedef, baslangic, teslim, kelime, durum

    def proje_listele(self):
        return self._listele(self._PROJE_SECIM, self._PROJE_ARAMA, "proje_id")

    def proje_ara(self, aranan):
        return self._listele(self._PROJE_SECIM, self._PROJE_ARAMA, "proje_id", aranan)

    def proje_ekle(self, oyun, musteri_id, kaynak, hedef, baslangic, teslim,
                   kelime, durum):
        alanlar = self._proje_dogrula(oyun, musteri_id, kaynak, hedef, baslangic,
                                      teslim, kelime, durum)
        return self.db.calistir(
            "INSERT INTO proje (oyun_adi, musteri_id, kaynak_dil, hedef_dil, "
            "baslangic_tarihi, teslim_tarihi, toplam_kelime, durum) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", alanlar)

    def proje_guncelle(self, kayit_id, oyun, musteri_id, kaynak, hedef, baslangic,
                       teslim, kelime, durum):
        eski = self._kayit("proje", kayit_id, "Proje")
        alanlar = self._proje_dogrula(oyun, musteri_id, kaynak, hedef, baslangic,
                                      teslim, kelime, durum, kayit_id)
        _, _, kaynak, hedef, baslangic, teslim, kelime, durum = alanlar

        ozet = self.db.tek(
            "SELECT COUNT(*) AS adet, COALESCE(SUM(kelime_sayisi), 0) AS kelime, "
            "SUM(durum <> %s) AS acik, "
            "SUM(teslim_tarihi NOT BETWEEN %s AND %s) AS disarida "
            "FROM gorev WHERE proje_id = %s",
            (TAMAMLANDI, baslangic, teslim, kayit_id))
        if ozet["adet"]:
            if (kaynak, hedef) != (eski["kaynak_dil"], eski["hedef_dil"]):
                raise ValueError("Görevi olan projenin dil çifti değiştirilemez.")
            if kelime < ozet["kelime"]:
                raise ValueError("Toplam kelime sayısı, görevlere dağıtılmış "
                                 f"{int(ozet['kelime'])} kelimeden az olamaz.")
            if ozet["disarida"]:
                raise ValueError(f"{int(ozet['disarida'])} görevin teslim tarihi yeni "
                                 "proje tarih aralığının dışında kalıyor.")
            if durum == TAMAMLANDI and ozet["acik"]:
                raise ValueError(f"Tamamlanmamış {int(ozet['acik'])} görev varken proje "
                                 "'Tamamlandı' yapılamaz.")
        self.db.calistir(
            "UPDATE proje SET oyun_adi = %s, musteri_id = %s, kaynak_dil = %s, "
            "hedef_dil = %s, baslangic_tarihi = %s, teslim_tarihi = %s, "
            "toplam_kelime = %s, durum = %s WHERE proje_id = %s", (*alanlar, kayit_id))

    def proje_sil(self, kayit_id):
        self._kayit("proje", kayit_id, "Proje")
        gorev = self._sayi("SELECT COUNT(*) FROM gorev WHERE proje_id = %s", (kayit_id,))
        terim = self._sayi("SELECT COUNT(*) FROM terim WHERE proje_id = %s", (kayit_id,))
        if gorev or terim:
            raise ValueError(f"Bu projeye bağlı {gorev} görev ve {terim} terim var. "
                             "Önce bunları silin.")
        self.db.calistir("DELETE FROM proje WHERE proje_id = %s", (kayit_id,))

    def proje_secenekleri(self):
        return self.db.sorgu(
            "SELECT proje_id, CONCAT(oyun_adi, ' (', hedef_dil, ')') FROM proje "
            "ORDER BY oyun_adi, hedef_dil")

    # Görev
    _GOREV_SECIM = (
        "SELECT g.gorev_id, g.proje_id, p.oyun_adi, g.cevirmen_id, "
        "CONCAT(c.ad, ' ', c.soyad), g.baslik, g.kelime_sayisi, g.teslim_tarihi, g.durum "
        "FROM gorev g "
        "JOIN proje p ON p.proje_id = g.proje_id "
        "JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id")
    _GOREV_ARAMA = (f"CONCAT_WS(' ', p.oyun_adi, c.ad, c.soyad, g.baslik, g.kelime_sayisi, "
                    f"{_tarih_sql('g.teslim_tarihi')}, g.durum)")
    _GOREV_SIRA = "g.teslim_tarihi, g.gorev_id"

    def _gorev_dogrula(self, proje_id, cevirmen_id, baslik, kelime, teslim, durum,
                       haric_id=None):
        proje = self._kayit("proje", proje_id, "Proje")
        cevirmen = self._kayit("cevirmen", cevirmen_id, "Çevirmen")
        baslik = d.metin_alani(baslik, "Görev Başlığı", en_az=2, en_cok=150)
        kelime = d.tam_sayi(kelime, "Kelime Sayısı", en_az=1, en_cok=10_000_000)
        teslim = d.tarih(teslim, "Teslim Tarihi")
        durum = d.secim(durum, "Durum", GOREV_DURUMLARI)

        if (cevirmen["kaynak_dil"], cevirmen["hedef_dil"]) != (
                proje["kaynak_dil"], proje["hedef_dil"]):
            raise ValueError(
                f"Çevirmenin dil çifti ({cevirmen['kaynak_dil']} → {cevirmen['hedef_dil']}) "
                f"projeyle uyuşmuyor ({proje['kaynak_dil']} → {proje['hedef_dil']}).")

        p_baslangic, p_teslim = proje["baslangic_tarihi"], proje["teslim_tarihi"]
        if not p_baslangic <= teslim <= p_teslim:
            raise ValueError(
                "Görevin teslim tarihi proje tarihleri arasında olmalıdır "
                f"({d.tarih_metni(p_baslangic)} – {d.tarih_metni(p_teslim)}).")

        dagitilan = self._sayi(
            "SELECT COALESCE(SUM(kelime_sayisi), 0) FROM gorev "
            "WHERE proje_id = %s AND gorev_id <> %s", (proje_id, haric_id or 0))
        if dagitilan + kelime > proje["toplam_kelime"]:
            raise ValueError(
                f"Projenin toplam kelime sayısı aşılıyor: proje {proje['toplam_kelime']} "
                f"kelime, diğer görevlere {dagitilan} kelime dağıtılmış "
                f"(en fazla {proje['toplam_kelime'] - dagitilan} kelime kaldı).")

        self._var_mi("gorev", "proje_id = %s AND baslik = %s", (proje_id, baslik),
                     haric_id, "Bu projede aynı başlıklı bir görev zaten var.")
        return proje, (proje_id, cevirmen_id, baslik, kelime, teslim, durum)

    def gorev_listele(self, proje_id=None):
        return self.gorev_ara("", proje_id)

    def gorev_ara(self, aranan, proje_id=None):
        kosullar, parametreler = [], []
        if proje_id is not None:
            kosullar.append("g.proje_id = %s")
            parametreler.append(proje_id)
        return self._listele(self._GOREV_SECIM, self._GOREV_ARAMA, self._GOREV_SIRA,
                             aranan, kosullar, parametreler)

    def gorev_ekle(self, proje_id, cevirmen_id, baslik, kelime, teslim, durum):
        proje, alanlar = self._gorev_dogrula(proje_id, cevirmen_id, baslik, kelime,
                                             teslim, durum)
        if proje["durum"] in (TAMAMLANDI, "İptal"):
            raise ValueError(f"'{proje['durum']}' durumundaki projeye görev eklenemez.")
        return self.db.calistir(
            "INSERT INTO gorev (proje_id, cevirmen_id, baslik, kelime_sayisi, "
            "teslim_tarihi, durum) VALUES (%s, %s, %s, %s, %s, %s)", alanlar)

    def gorev_guncelle(self, kayit_id, proje_id, cevirmen_id, baslik, kelime,
                       teslim, durum):
        self._kayit("gorev", kayit_id, "Görev")
        proje, alanlar = self._gorev_dogrula(proje_id, cevirmen_id, baslik, kelime,
                                             teslim, durum, kayit_id)
        if proje["durum"] == TAMAMLANDI and alanlar[-1] != TAMAMLANDI:
            raise ValueError("Tamamlanmış bir projenin görevi tamamlanmamış "
                             "duruma alınamaz. Önce proje durumunu değiştirin.")
        self.db.calistir(
            "UPDATE gorev SET proje_id = %s, cevirmen_id = %s, baslik = %s, "
            "kelime_sayisi = %s, teslim_tarihi = %s, durum = %s WHERE gorev_id = %s",
            (*alanlar, kayit_id))

    def gorev_sil(self, kayit_id):
        self._kayit("gorev", kayit_id, "Görev")
        self.db.calistir("DELETE FROM gorev WHERE gorev_id = %s", (kayit_id,))

    # Terim sözlüğü
    _TERIM_SECIM = ("SELECT t.terim_id, t.proje_id, p.oyun_adi, t.kaynak_terim, "
                    "t.hedef_terim, COALESCE(t.aciklama, '') "
                    "FROM terim t JOIN proje p ON p.proje_id = t.proje_id")
    _TERIM_ARAMA = "CONCAT_WS(' ', p.oyun_adi, t.kaynak_terim, t.hedef_terim, t.aciklama)"

    def _terim_dogrula(self, proje_id, kaynak, hedef, aciklama, haric_id=None):
        self._kayit("proje", proje_id, "Proje")
        kaynak = d.metin_alani(kaynak, "Kaynak Terim", en_cok=100)
        hedef = d.metin_alani(hedef, "Hedef Terim", en_cok=100)
        aciklama = d.metin_alani(aciklama, "Not", en_cok=300, zorunlu_mu=False) or None
        self._var_mi("terim", "proje_id = %s AND kaynak_terim = %s", (proje_id, kaynak),
                     haric_id, "Bu terim bu projenin sözlüğünde zaten var.")
        return proje_id, kaynak, hedef, aciklama

    def terim_listele(self, proje_id=None):
        return self.terim_ara("", proje_id)

    def terim_ara(self, aranan, proje_id=None):
        kosullar, parametreler = [], []
        if proje_id is not None:
            kosullar.append("t.proje_id = %s")
            parametreler.append(proje_id)
        return self._listele(self._TERIM_SECIM, self._TERIM_ARAMA, "p.oyun_adi, t.kaynak_terim",
                             aranan, kosullar, parametreler)

    def terim_ekle(self, proje_id, kaynak, hedef, aciklama):
        alanlar = self._terim_dogrula(proje_id, kaynak, hedef, aciklama)
        return self.db.calistir(
            "INSERT INTO terim (proje_id, kaynak_terim, hedef_terim, aciklama) "
            "VALUES (%s, %s, %s, %s)", alanlar)

    def terim_guncelle(self, kayit_id, proje_id, kaynak, hedef, aciklama):
        self._kayit("terim", kayit_id, "Terim")
        alanlar = self._terim_dogrula(proje_id, kaynak, hedef, aciklama, kayit_id)
        self.db.calistir(
            "UPDATE terim SET proje_id = %s, kaynak_terim = %s, hedef_terim = %s, "
            "aciklama = %s WHERE terim_id = %s", (*alanlar, kayit_id))

    def terim_sil(self, kayit_id):
        self._kayit("terim", kayit_id, "Terim")
        self.db.calistir("DELETE FROM terim WHERE terim_id = %s", (kayit_id,))

    # Panel
    def panel_ozeti(self):
        """(toplam proje, devam eden proje, aktif çevirmen, bekleyen görev)"""
        satir = self.db.sorgu(
            "SELECT (SELECT COUNT(*) FROM proje), "
            "(SELECT COUNT(*) FROM proje WHERE durum = 'Devam Ediyor'), "
            "(SELECT COUNT(DISTINCT cevirmen_id) FROM gorev WHERE durum <> %s), "
            "(SELECT COUNT(*) FROM gorev WHERE durum <> %s)",
            (TAMAMLANDI, TAMAMLANDI))[0]
        return tuple(int(x) for x in satir)

    def yaklasan_gorevler(self, bugun=None):
        """Gecikmiş veya YAKLASAN_GUN içinde teslimi olan, bitmemiş görevler."""
        sinir = (bugun or date.today()) + timedelta(days=YAKLASAN_GUN)
        return self.db.sorgu(
            "SELECT g.baslik, p.oyun_adi, CONCAT(c.ad, ' ', c.soyad), g.teslim_tarihi, g.durum "
            "FROM gorev g "
            "JOIN proje p ON p.proje_id = g.proje_id "
            "JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id "
            "WHERE g.durum <> %s AND g.teslim_tarihi <= %s "
            "ORDER BY g.teslim_tarihi, g.gorev_id", (TAMAMLANDI, sinir))
