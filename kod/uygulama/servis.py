"""İş kuralları: arayüzün çağırdığı bütün metotlar burada.

Akış (ekle / güncelle):
    1. Formdan gelen değerlerle bir model nesnesi oluşturulur (modeller.py).
    2. Nesne kendini doğrular: dogrula() hata mesajı döndürürse ValueError atılır.
    3. Birden fazla kaydı ilgilendiren kurallar burada kontrol edilir
       (tekrar eden kayıt, dil çifti uyumu, kelime toplamı...).
    4. VeriTabani nesneyi kaydeder.

Bu dosyada SQL yoktur; bütün sorgular VeriTabani sınıfındadır. Kurala aykırı
her durumda kullanıcıya gösterilecek mesajla ValueError atılır.
"""
from datetime import date, timedelta

from uygulama import dogrulama as d
from uygulama.modeller import Cevirmen, Gorev, Musteri, Proje, Terim, Yetkili
from uygulama.rapor import Rapor
from uygulama.sabitler import (BEKLEMEDE, DEVAM_EDIYOR, EN_FAZLA_ACIK_GOREV, IPTAL,
                               TAMAMLANDI)
from uygulama.veritabani import VeriTabani

YAKLASAN_GUN = 14            # panelde gösterilecek teslim aralığı (gün)


class Servis:
    def __init__(self, db=None):
        self.db = db or VeriTabani()

    # Ortak yardımcılar
    def _dogrula(self, kayit):
        """Modelin kendi kontrolü; hata mesajı dönerse işlemi durdurur."""
        hata = kayit.dogrula()
        if hata:
            raise ValueError(hata)

    def _bul(self, tablo, kayit_id, alan):
        """Seçilen kaydı sözlük olarak döndürür; yoksa anlaşılır bir hata verir."""
        d.kayit_secimi(kayit_id, alan)
        kayit = self.db.getir(tablo, kayit_id)
        if kayit is None:
            raise ValueError(f"Seçilen {alan.lower()} bulunamadı; liste yenilenmiş olabilir.")
        return kayit

    def _tekrar_olmasin(self, kayit, kosullar, mesaj):
        """Aynı bilgilerle başka bir kayıt varsa hata verir."""
        if self.db.baska_kayit_var_mi(kayit.TABLO, kosullar, kayit.id):
            raise ValueError(mesaj)

    # Müşteri
    def musteri_listele(self):
        return self.db.musteri_listele()

    def musteri_ara(self, aranan):
        return self.db.musteri_listele(aranan)

    def musteri_ekle(self, firma, ad, soyad, eposta, telefon):
        return self._musteri_kaydet(Musteri(firma, Yetkili(ad, soyad, eposta, telefon)))

    def musteri_guncelle(self, kayit_id, firma, ad, soyad, eposta, telefon):
        self._bul("musteri", kayit_id, "Müşteri")
        self._musteri_kaydet(Musteri(firma, Yetkili(ad, soyad, eposta, telefon),
                                     kayit_id=kayit_id))

    def _musteri_kaydet(self, musteri):
        self._dogrula(musteri)
        self._tekrar_olmasin(musteri, {"firma_adi": musteri.firma_adi},
                             "Bu firma adıyla kayıtlı bir müşteri zaten var.")
        self._tekrar_olmasin(musteri, {"eposta": musteri.yetkili.eposta},
                             "Bu e-posta adresi başka bir müşteriye ait.")
        return self.db.kaydet(musteri)

    def musteri_sil(self, kayit_id):
        self._bul("musteri", kayit_id, "Müşteri")
        adet = self.db.bagli_kayit_sayisi("proje", "musteri_id", kayit_id)
        if adet:
            raise ValueError(f"Bu müşteriye ait {adet} proje var. "
                             "Önce projeleri silin veya başka müşteriye aktarın.")
        self.db.sil("musteri", kayit_id)

    def musteri_secenekleri(self):
        return self.db.musteri_secenekleri()

    # Çevirmen
    def cevirmen_listele(self):
        return self.db.cevirmen_listele()

    def cevirmen_ara(self, aranan):
        return self.db.cevirmen_listele(aranan)

    def cevirmen_ekle(self, ad, soyad, eposta, telefon, kaynak, hedef, deneyim, ucret):
        return self._cevirmen_kaydet(
            Cevirmen(ad, soyad, eposta, telefon, kaynak, hedef, deneyim, ucret))

    def cevirmen_guncelle(self, kayit_id, ad, soyad, eposta, telefon, kaynak,
                          hedef, deneyim, ucret):
        self._bul("cevirmen", kayit_id, "Çevirmen")
        self._cevirmen_kaydet(
            Cevirmen(ad, soyad, eposta, telefon, kaynak, hedef, deneyim, ucret,
                     kayit_id=kayit_id))

    def _cevirmen_kaydet(self, cevirmen):
        self._dogrula(cevirmen)
        self._tekrar_olmasin(cevirmen, {"eposta": cevirmen.eposta},
                             "Bu e-posta adresi başka bir çevirmene ait.")
        if not cevirmen.yeni_mi:
            # Atandığı görevlerin projeleriyle dil çifti uyumu korunmalı
            uyumsuz = self.db.uyumsuz_gorev_projesi(cevirmen.id, *cevirmen.dil_cifti)
            if uyumsuz:
                raise ValueError(
                    "Çevirmenin dil çifti, atandığı görevlerin projeleriyle uyuşmuyor "
                    f"(ör. '{uyumsuz['oyun_adi']}': {uyumsuz['kaynak_dil']} → "
                    f"{uyumsuz['hedef_dil']}).")
        return self.db.kaydet(cevirmen)

    def cevirmen_sil(self, kayit_id):
        self._bul("cevirmen", kayit_id, "Çevirmen")
        adet = self.db.bagli_kayit_sayisi("gorev", "cevirmen_id", kayit_id)
        if adet:
            raise ValueError(f"Bu çevirmene atanmış {adet} görev var. "
                             "Önce görevleri silin veya başka çevirmene atayın.")
        self.db.sil("cevirmen", kayit_id)

    def cevirmen_secenekleri(self):
        return self.db.cevirmen_secenekleri()

    # Proje
    def proje_listele(self):
        return self.db.proje_listele()

    def proje_ara(self, aranan):
        return self.db.proje_listele(aranan)

    def proje_ekle(self, oyun, musteri_id, kaynak, hedef, baslangic, teslim,
                   kelime, durum):
        return self._proje_kaydet(
            Proje(oyun, musteri_id, kaynak, hedef, baslangic, teslim, kelime, durum))

    def proje_guncelle(self, kayit_id, oyun, musteri_id, kaynak, hedef, baslangic,
                       teslim, kelime, durum):
        eski = self._bul("proje", kayit_id, "Proje")
        proje = Proje(oyun, musteri_id, kaynak, hedef, baslangic, teslim, kelime, durum,
                      kayit_id=kayit_id)
        self._proje_kaydet(proje, eski)

    def _proje_kaydet(self, proje, eski=None):
        self._dogrula(proje)
        self._bul("musteri", proje.musteri_id, "Müşteri")
        self._tekrar_olmasin(
            proje, {"musteri_id": proje.musteri_id, "oyun_adi": proje.oyun_adi,
                    "kaynak_dil": proje.kaynak_dil, "hedef_dil": proje.hedef_dil},
            "Bu müşteri için aynı oyun ve dil çiftiyle bir proje zaten var.")
        if eski is not None:
            self._gorevlerle_uyumlu_mu(proje, eski)
        return self.db.kaydet(proje)

    def _gorevlerle_uyumlu_mu(self, proje, eski):
        """Güncellenen proje, mevcut görevleriyle çelişmemeli."""
        ozet = self.db.proje_gorev_ozeti(proje.id, proje.baslangic, proje.teslim,
                                         TAMAMLANDI)
        if not ozet["adet"]:
            return
        if proje.dil_cifti != (eski["kaynak_dil"], eski["hedef_dil"]):
            raise ValueError("Görevi olan projenin dil çifti değiştirilemez.")
        if proje.toplam_kelime < ozet["kelime"]:
            raise ValueError("Toplam kelime sayısı, görevlere dağıtılmış "
                             f"{ozet['kelime']} kelimeden az olamaz.")
        if ozet["disarida"]:
            raise ValueError(f"{ozet['disarida']} görevin teslim tarihi yeni "
                             "proje tarih aralığının dışında kalıyor.")
        if proje.tamamlandi_mi and ozet["acik"]:
            raise ValueError(f"Tamamlanmamış {ozet['acik']} görev varken proje "
                             "'Tamamlandı' yapılamaz.")

    def proje_sil(self, kayit_id):
        self._bul("proje", kayit_id, "Proje")
        gorev = self.db.bagli_kayit_sayisi("gorev", "proje_id", kayit_id)
        terim = self.db.bagli_kayit_sayisi("terim", "proje_id", kayit_id)
        if gorev or terim:
            raise ValueError(f"Bu projeye bağlı {gorev} görev ve {terim} terim var. "
                             "Önce bunları silin.")
        self.db.sil("proje", kayit_id)

    def proje_secenekleri(self):
        return self.db.proje_secenekleri()

    # Görev
    def gorev_listele(self, proje_id=None):
        return self.db.gorev_listele(None, proje_id)

    def gorev_ara(self, aranan, proje_id=None):
        return self.db.gorev_listele(aranan, proje_id)

    def gorev_ekle(self, proje_id, cevirmen_id, baslik, kelime, teslim, durum):
        return self._gorev_kaydet(Gorev(proje_id, cevirmen_id, baslik, kelime, teslim, durum))

    def gorev_guncelle(self, kayit_id, proje_id, cevirmen_id, baslik, kelime,
                       teslim, durum):
        self._bul("gorev", kayit_id, "Görev")
        self._gorev_kaydet(Gorev(proje_id, cevirmen_id, baslik, kelime, teslim, durum,
                                 kayit_id=kayit_id))

    def _gorev_kaydet(self, gorev):
        self._dogrula(gorev)
        proje = self._bul("proje", gorev.proje_id, "Proje")
        cevirmen = self._bul("cevirmen", gorev.cevirmen_id, "Çevirmen")

        # Çevirmen projenin dil çiftinde çalışmalı
        if (cevirmen["kaynak_dil"], cevirmen["hedef_dil"]) != (
                proje["kaynak_dil"], proje["hedef_dil"]):
            raise ValueError(
                f"Çevirmenin dil çifti ({cevirmen['kaynak_dil']} → {cevirmen['hedef_dil']}) "
                f"projeyle uyuşmuyor ({proje['kaynak_dil']} → {proje['hedef_dil']}).")

        # Teslim tarihi proje tarihleri içinde olmalı
        p_baslangic, p_teslim = proje["baslangic_tarihi"], proje["teslim_tarihi"]
        if not p_baslangic <= gorev.teslim <= p_teslim:
            raise ValueError(
                "Görevin teslim tarihi proje tarihleri arasında olmalıdır "
                f"({d.tarih_metni(p_baslangic)} – {d.tarih_metni(p_teslim)}).")

        # Görevlerin kelime toplamı projeyi aşmamalı
        dagitilan = self.db.dagitilan_kelime(gorev.proje_id, gorev.id)
        if dagitilan + gorev.kelime_sayisi > proje["toplam_kelime"]:
            raise ValueError(
                f"Projenin toplam kelime sayısı aşılıyor: proje {proje['toplam_kelime']} "
                f"kelime, diğer görevlere {dagitilan} kelime dağıtılmış "
                f"(en fazla {proje['toplam_kelime'] - dagitilan} kelime kaldı).")

        # Bir çevirmenin aynı anda en fazla EN_FAZLA_ACIK_GOREV açık görevi olabilir
        if not gorev.tamamlandi_mi:
            acik = self.db.acik_gorev_sayisi(gorev.cevirmen_id, TAMAMLANDI, gorev.id)
            if acik >= EN_FAZLA_ACIK_GOREV:
                raise ValueError(
                    f"{cevirmen['ad']} {cevirmen['soyad']} adlı çevirmenin zaten {acik} "
                    f"açık görevi var (en fazla {EN_FAZLA_ACIK_GOREV}). Önce bir görevini "
                    "tamamlayın veya başka bir çevirmen seçin.")

        self._tekrar_olmasin(gorev, {"proje_id": gorev.proje_id, "baslik": gorev.baslik},
                             "Bu projede aynı başlıklı bir görev zaten var.")

        # Projenin durumu
        if gorev.yeni_mi and proje["durum"] in (TAMAMLANDI, IPTAL):
            raise ValueError(f"'{proje['durum']}' durumundaki projeye görev eklenemez.")
        if not gorev.yeni_mi and proje["durum"] == TAMAMLANDI and not gorev.tamamlandi_mi:
            raise ValueError("Tamamlanmış bir projenin görevi tamamlanmamış "
                             "duruma alınamaz. Önce proje durumunu değiştirin.")
        return self.db.kaydet(gorev)

    def gorev_sil(self, kayit_id):
        self._bul("gorev", kayit_id, "Görev")
        self.db.sil("gorev", kayit_id)

    # Terim sözlüğü
    def terim_listele(self, proje_id=None):
        return self.db.terim_listele(None, proje_id)

    def terim_ara(self, aranan, proje_id=None):
        return self.db.terim_listele(aranan, proje_id)

    def terim_ekle(self, proje_id, kaynak, hedef, aciklama):
        return self._terim_kaydet(Terim(proje_id, kaynak, hedef, aciklama))

    def terim_guncelle(self, kayit_id, proje_id, kaynak, hedef, aciklama):
        self._bul("terim", kayit_id, "Terim")
        self._terim_kaydet(Terim(proje_id, kaynak, hedef, aciklama, kayit_id=kayit_id))

    def _terim_kaydet(self, terim):
        self._dogrula(terim)
        self._bul("proje", terim.proje_id, "Proje")
        self._tekrar_olmasin(
            terim, {"proje_id": terim.proje_id, "kaynak_terim": terim.kaynak_terim},
            "Bu terim bu projenin sözlüğünde zaten var.")
        return self.db.kaydet(terim)

    def terim_sil(self, kayit_id):
        self._bul("terim", kayit_id, "Terim")
        self.db.sil("terim", kayit_id)

    # Panel
    def panel_ozeti(self):
        """(toplam proje, devam eden proje, aktif çevirmen, bekleyen görev)"""
        return self.db.panel_ozeti(DEVAM_EDIYOR, TAMAMLANDI)

    def yaklasan_gorevler(self, bugun=None):
        """Gecikmiş veya YAKLASAN_GUN içinde teslimi olan, bitmemiş görevler."""
        son_tarih = (bugun or date.today()) + timedelta(days=YAKLASAN_GUN)
        return self.db.yaklasan_gorevler(son_tarih, TAMAMLANDI)

    def genel_rapor(self, bugun=None):
        """Bütün görevlerden Rapor nesnesi oluşturur."""
        rapor = Rapor(bugun)
        for _, _, _, _, _, _, kelime, teslim, durum, _ in self.db.gorev_listele():
            rapor.gorev_ekle(kelime, teslim, durum)
        return rapor

    def rapor_gecikmis_gorevler(self, bugun=None):
        return self.db.gecikmis_gorevler(bugun or date.today(), TAMAMLANDI)

    def rapor_cevirmen_is_yuku(self):
        return self.db.cevirmen_is_yuku(TAMAMLANDI)

    def rapor_cevirmen_performansi(self):
        return self.db.cevirmen_performansi(TAMAMLANDI)

    def rapor_musteri_ozeti(self):
        return self.db.musteri_ozeti(DEVAM_EDIYOR)

    def rapor_dil_cifti_ozeti(self):
        return self.db.dil_cifti_ozeti(IPTAL)

    def rapor_dagitilmamis_kelime(self):
        return self.db.dagitilmamis_kelime((BEKLEMEDE, DEVAM_EDIYOR))

    def rapor_bostaki_cevirmenler(self):
        return self.db.bostaki_cevirmenler(TAMAMLANDI)
