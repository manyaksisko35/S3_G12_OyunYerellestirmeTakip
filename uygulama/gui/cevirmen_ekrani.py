"""Çevirmen ekranı."""
from decimal import Decimal

from uygulama.dogrulama import para_metni
from uygulama.gui.ortak import CrudEkrani, Girdi, Secim, onizleme
from uygulama.sabitler import DILLER


class CevirmenEkrani(CrudEkrani):
    BASLIK = "Çevirmenler"
    ACIKLAMA = "Çeviri ekibi"
    AD = "cevirmen"
    SUTUNLAR = [("Ad Soyad", 135), ("E-posta", 185), ("Telefon", 120),
                ("Dil Çifti", 165), ("Deneyim", 75), ("Ücret", 90)]

    def tablo_degerleri(self, satir):
        _, ad, soyad, eposta, telefon, kaynak, hedef, deneyim, ucret = satir
        return (f"{ad} {soyad}", eposta, telefon, f"{kaynak} → {hedef}", f"{deneyim} yıl",
                para_metni(ucret))

    def form_degerleri(self, satir):
        *bilgiler, ucret = satir[1:]
        # formda virgüllü görünsün (0,45)
        return (*bilgiler, "" if ucret is None else str(ucret).replace(".", ","))

    def form_olustur(self, form):
        self.alanlar = [
            Girdi(form, "Ad"),
            Girdi(form, "Soyad"),
            Girdi(form, "E-posta"),
            Girdi(form, "Telefon"),
            Secim(form, "Kaynak Dil", DILLER),
            Secim(form, "Hedef Dil", DILLER),
            Girdi(form, "Deneyim Yılı"),
            Girdi(form, "Kelime Ücreti (₺)", "0,45"),
        ]


if __name__ == "__main__":
    onizleme(CevirmenEkrani, [
        (1, "Elif", "Aydın", "elif@ornek.com", "0533 000 00 01", "İngilizce", "Türkçe", 5,
         Decimal("0.40")),
        (2, "Can", "Yıldız", "can@ornek.com", "0533 000 00 02", "Japonca", "Türkçe", 3,
         Decimal("0.75")),
    ])
