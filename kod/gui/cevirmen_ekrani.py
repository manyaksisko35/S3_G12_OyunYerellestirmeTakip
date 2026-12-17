"""Çevirmen ekranı."""
import os
import sys

# Dosya tek başına çalıştırılabilsin (önizleme) diye proje kökünü yola ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.ortak import DILLER, CrudEkrani, Girdi, Secim, onizleme  # noqa: E402


class CevirmenEkrani(CrudEkrani):
    BASLIK = "Çevirmenler"
    AD = "cevirmen"
    SUTUNLAR = [("Ad", 100), ("Soyad", 100), ("E-posta", 170), ("Telefon", 120),
                ("Kaynak Dil", 100), ("Hedef Dil", 100), ("Deneyim (yıl)", 110)]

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
