"""Müşteri (oyun stüdyosu) ekranı."""
import os
import sys

# Dosya tek başına çalıştırılabilsin (önizleme) diye proje kökünü yola ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.ortak import CrudEkrani, Girdi, onizleme  # noqa: E402


class MusteriEkrani(CrudEkrani):
    BASLIK = "Müşteriler"
    AD = "musteri"
    SUTUNLAR = [("Firma Adı", 170), ("Yetkili Adı", 110), ("Yetkili Soyadı", 120),
                ("E-posta", 180), ("Telefon", 120)]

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
