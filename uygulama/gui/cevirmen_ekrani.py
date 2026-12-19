"""Çevirmen ekranı."""
from uygulama.gui.ortak import CrudEkrani, Girdi, Secim, onizleme
from uygulama.sabitler import DILLER


class CevirmenEkrani(CrudEkrani):
    BASLIK = "Çevirmenler"
    ACIKLAMA = "Çeviri ekibi"
    AD = "cevirmen"
    SUTUNLAR = [("Ad Soyad", 135), ("E-posta", 185), ("Telefon", 120),
                ("Dil Çifti", 165), ("Deneyim", 75)]

    def tablo_degerleri(self, satir):
        _, ad, soyad, eposta, telefon, kaynak, hedef, deneyim = satir
        return (f"{ad} {soyad}", eposta, telefon, f"{kaynak} → {hedef}", f"{deneyim} yıl")

    def form_olustur(self, form):
        self.alanlar = [
            Girdi(form, "Ad"),
            Girdi(form, "Soyad"),
            Girdi(form, "E-posta"),
            Girdi(form, "Telefon"),
            Secim(form, "Kaynak Dil", DILLER),
            Secim(form, "Hedef Dil", DILLER),
            Girdi(form, "Deneyim Yılı"),
        ]


if __name__ == "__main__":
    onizleme(CevirmenEkrani, [
        (1, "Elif", "Aydın", "elif@ornek.com", "0533 000 00 01", "İngilizce", "Türkçe", 5),
        (2, "Can", "Yıldız", "can@ornek.com", "0533 000 00 02", "Japonca", "Türkçe", 3),
    ])
