"""Müşteri (oyun stüdyosu) ekranı."""
from uygulama.gui.ortak import CrudEkrani, Girdi, onizleme


class MusteriEkrani(CrudEkrani):
    BASLIK = "Müşteriler"
    ACIKLAMA = "Oyun stüdyoları ve yetkilileri"
    AD = "musteri"
    SUTUNLAR = [("Firma", 165), ("Yetkili", 140), ("E-posta", 195), ("Telefon", 120)]

    def tablo_degerleri(self, satir):
        _, firma, ad, soyad, eposta, telefon = satir
        return (firma, f"{ad} {soyad}", eposta, telefon)

    def form_olustur(self, form):
        self.alanlar = [
            Girdi(form, "Firma Adı"),
            Girdi(form, "Yetkili Adı"),
            Girdi(form, "Yetkili Soyadı"),
            Girdi(form, "E-posta"),
            Girdi(form, "Telefon"),
        ]


if __name__ == "__main__":
    onizleme(MusteriEkrani, [
        (1, "Pixel Forge", "Ayşe", "Demir", "ayse@pixelforge.com", "0532 000 00 01"),
        (2, "Nova Games", "Mert", "Kaya", "mert@novagames.com", "0532 000 00 02"),
    ])
