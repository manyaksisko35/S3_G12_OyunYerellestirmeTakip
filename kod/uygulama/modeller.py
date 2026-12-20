"""Veritabanındaki kayıtların Python sınıfları.

Sınıf ağacı:
    Kayit                ortak ebeveyn: kimlik (id) ve doğrulama akışı
    ├── Kisi             ad, soyad, e-posta, telefon
    │   ├── Cevirmen     + dil çifti, deneyim
    │   └── Yetkili      müşteri firmanın iletişim kişisi
    ├── Musteri          firma adı + bir Yetkili
    ├── Proje
    ├── Gorev
    └── Terim

Her sınıf `_kontrol_et()` metodunda kendi alanlarını kontrol eder ve temizler
(ör. telefonu '0532 123 45 67' biçimine çevirir). Dışarıdan `dogrula()`
çağrılır: hata yoksa None, varsa kullanıcıya gösterilecek mesajı döndürür.
"""
from uygulama import dogrulama as d
from uygulama.sabitler import DILLER, GOREV_DURUMLARI, PROJE_DURUMLARI, TAMAMLANDI


class Kayit:
    """Bütün kayıtların ebeveyni."""
    TABLO = ""                               # kaydın tutulduğu tablo

    def __init__(self, kayit_id=None):
        self._id = kayit_id                  # dışarıdan değiştirilmesin diye gizli

    @property
    def id(self):
        """Kaydın veritabanındaki numarası; yeni kayıtta None."""
        return self._id

    @property
    def yeni_mi(self):
        return self._id is None

    def dogrula(self):
        """Alanları kontrol eder. Hata yoksa None, varsa hata mesajı döndürür."""
        try:
            self._kontrol_et()
        except ValueError as hata:
            return str(hata)
        return None

    def _kontrol_et(self):
        """Alt sınıflar kendi alanlarını burada kontrol eder; hatada ValueError."""
        raise NotImplementedError

    def degerler(self):
        """Veritabanına yazılacak değerler, tablodaki sütun sırasıyla."""
        raise NotImplementedError


class Kisi(Kayit):
    """Adı, soyadı ve iletişim bilgisi olan herkes."""
    AD_ETIKETI = "Ad"                        # hata mesajlarında görünen alan adları
    SOYAD_ETIKETI = "Soyad"

    def __init__(self, ad, soyad, eposta, telefon, kayit_id=None):
        super().__init__(kayit_id)
        self.ad = ad
        self.soyad = soyad
        self.eposta = eposta
        self.telefon = telefon

    @property
    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def _kontrol_et(self):
        self.ad = d.isim(self.ad, self.AD_ETIKETI)
        self.soyad = d.isim(self.soyad, self.SOYAD_ETIKETI)
        self.eposta = d.eposta(self.eposta)
        self.telefon = d.telefon(self.telefon)

    def degerler(self):
        return (self.ad, self.soyad, self.eposta, self.telefon)


class Cevirmen(Kisi):
    """Kişi bilgilerine ek olarak dil çifti ve deneyimi olan çevirmen."""
    TABLO = "cevirmen"

    def __init__(self, ad, soyad, eposta, telefon, kaynak_dil, hedef_dil, deneyim,
                 kelime_ucreti, kayit_id=None):
        super().__init__(ad, soyad, eposta, telefon, kayit_id)
        self.kaynak_dil = kaynak_dil
        self.hedef_dil = hedef_dil
        self.deneyim = deneyim
        self.kelime_ucreti = kelime_ucreti

    @property
    def dil_cifti(self):
        return (self.kaynak_dil, self.hedef_dil)

    def _kontrol_et(self):
        super()._kontrol_et()                # ad, soyad, e-posta, telefon
        self.kaynak_dil, self.hedef_dil = d.dil_cifti(self.kaynak_dil, self.hedef_dil,
                                                      DILLER)
        self.deneyim = d.tam_sayi(self.deneyim, "Deneyim Yılı", en_az=0, en_cok=60)
        self.kelime_ucreti = d.ucret(self.kelime_ucreti, "Kelime Ücreti")

    def degerler(self):
        return super().degerler() + (self.kaynak_dil, self.hedef_dil, self.deneyim,
                                     self.kelime_ucreti)


class Yetkili(Kisi):
    """Müşteri firmadaki iletişim kişisi. Ayrı tablosu yok, müşteri satırında
    tutulur; yalnızca hata mesajlarındaki alan adları farklıdır."""
    AD_ETIKETI = "Yetkili Adı"
    SOYAD_ETIKETI = "Yetkili Soyadı"


class Musteri(Kayit):
    """Oyun stüdyosu; bir yetkili kişisi vardır."""
    TABLO = "musteri"

    def __init__(self, firma_adi, yetkili, kayit_id=None):
        super().__init__(kayit_id)
        self.firma_adi = firma_adi
        self.yetkili = yetkili               # Yetkili nesnesi

    def _kontrol_et(self):
        self.firma_adi = d.metin_alani(self.firma_adi, "Firma Adı", en_az=2, en_cok=100)
        hata = self.yetkili.dogrula()
        if hata:
            raise ValueError(hata)

    def degerler(self):
        return (self.firma_adi, *self.yetkili.degerler())


class Proje(Kayit):
    """Bir müşterinin bir oyununun, bir dil çiftine çevirisi."""
    TABLO = "proje"

    def __init__(self, oyun_adi, musteri_id, kaynak_dil, hedef_dil, baslangic, teslim,
                 toplam_kelime, durum, kayit_id=None):
        super().__init__(kayit_id)
        self.oyun_adi = oyun_adi
        self.musteri_id = musteri_id
        self.kaynak_dil = kaynak_dil
        self.hedef_dil = hedef_dil
        self.baslangic = baslangic
        self.teslim = teslim
        self.toplam_kelime = toplam_kelime
        self.durum = durum

    @property
    def dil_cifti(self):
        return (self.kaynak_dil, self.hedef_dil)

    @property
    def tamamlandi_mi(self):
        return self.durum == TAMAMLANDI

    def _kontrol_et(self):
        self.oyun_adi = d.metin_alani(self.oyun_adi, "Oyun Adı", en_az=1, en_cok=100)
        d.kayit_secimi(self.musteri_id, "Müşteri")
        self.kaynak_dil, self.hedef_dil = d.dil_cifti(self.kaynak_dil, self.hedef_dil,
                                                      DILLER)
        self.baslangic = d.tarih(self.baslangic, "Başlangıç Tarihi")
        self.teslim = d.tarih(self.teslim, "Teslim Tarihi")
        if self.teslim < self.baslangic:
            raise ValueError("Teslim tarihi başlangıç tarihinden önce olamaz.")
        self.toplam_kelime = d.tam_sayi(self.toplam_kelime, "Toplam Kelime Sayısı",
                                        en_az=1, en_cok=10_000_000)
        self.durum = d.secim(self.durum, "Durum", PROJE_DURUMLARI)

    def degerler(self):
        return (self.oyun_adi, self.musteri_id, self.kaynak_dil, self.hedef_dil,
                self.baslangic, self.teslim, self.toplam_kelime, self.durum)


class Gorev(Kayit):
    """Projenin bir parçasının bir çevirmene verilmesi."""
    TABLO = "gorev"

    def __init__(self, proje_id, cevirmen_id, baslik, kelime_sayisi, teslim, durum,
                 kayit_id=None):
        super().__init__(kayit_id)
        self.proje_id = proje_id
        self.cevirmen_id = cevirmen_id
        self.baslik = baslik
        self.kelime_sayisi = kelime_sayisi
        self.teslim = teslim
        self.durum = durum

    @property
    def tamamlandi_mi(self):
        return self.durum == TAMAMLANDI

    def _kontrol_et(self):
        d.kayit_secimi(self.proje_id, "Proje")
        d.kayit_secimi(self.cevirmen_id, "Çevirmen")
        self.baslik = d.metin_alani(self.baslik, "Görev Başlığı", en_az=2, en_cok=150)
        self.kelime_sayisi = d.tam_sayi(self.kelime_sayisi, "Kelime Sayısı", en_az=1,
                                        en_cok=10_000_000)
        self.teslim = d.tarih(self.teslim, "Teslim Tarihi")
        self.durum = d.secim(self.durum, "Durum", GOREV_DURUMLARI)

    def degerler(self):
        return (self.proje_id, self.cevirmen_id, self.baslik, self.kelime_sayisi,
                self.teslim, self.durum)


class Terim(Kayit):
    """Projenin sözlüğündeki bir terim ve çevirisi."""
    TABLO = "terim"

    def __init__(self, proje_id, kaynak_terim, hedef_terim, aciklama, kayit_id=None):
        super().__init__(kayit_id)
        self.proje_id = proje_id
        self.kaynak_terim = kaynak_terim
        self.hedef_terim = hedef_terim
        self.aciklama = aciklama

    def _kontrol_et(self):
        d.kayit_secimi(self.proje_id, "Proje")
        self.kaynak_terim = d.metin_alani(self.kaynak_terim, "Kaynak Terim", en_cok=100)
        self.hedef_terim = d.metin_alani(self.hedef_terim, "Hedef Terim", en_cok=100)
        if self.kaynak_terim.lower() == self.hedef_terim.lower():
            raise ValueError("Kaynak terim ile hedef terim aynı olamaz.")
        # Not alanı isteğe bağlı; boşsa veritabanına NULL yazılır
        self.aciklama = d.metin_alani(self.aciklama, "Not", en_cok=300,
                                      zorunlu_mu=False) or None

    def degerler(self):
        return (self.proje_id, self.kaynak_terim, self.hedef_terim, self.aciklama)
