"""Çeviri görevleri ekranı."""
from decimal import Decimal

from uygulama.dogrulama import para_metni
from uygulama.gui.ortak import CrudEkrani, Girdi, KayitSecim, Secim, onizleme
from uygulama.sabitler import GOREV_DURUMLARI as DURUMLAR


class GorevEkrani(CrudEkrani):
    BASLIK = "Görevler"
    ACIKLAMA = "Çevirmenlere dağıtılan işler"
    AD = "gorev"
    SUTUNLAR = [("Proje", 150), ("Çevirmen", 125), ("Görev Başlığı", 200),
                ("Kelime", 70), ("Tutar", 100), ("Teslim", 95), ("Durum", 105)]
    PROJE_FILTRESI = True

    def form_olustur(self, form):
        self.proje = KayitSecim(form, "Proje")
        self.cevirmen = KayitSecim(form, "Çevirmen")
        self.alanlar = [
            self.proje,
            self.cevirmen,
            Girdi(form, "Görev Başlığı", "Diyaloglar - Bölüm 1"),
            Girdi(form, "Kelime Sayısı"),
            Girdi(form, "Teslim Tarihi", "GG.AA.YYYY"),
            Secim(form, "Durum", DURUMLAR),
        ]

    def secenekleri_yukle(self):
        projeler = self.secenek_al("proje_secenekleri")
        self.proje.doldur(projeler)
        self.filtre_doldur(projeler)
        self.cevirmen.doldur(self.secenek_al("cevirmen_secenekleri"))

    def tablo_degerleri(self, satir):
        _, _, proje, _, cevirmen, baslik, kelime, teslim, durum, tutar = satir
        return (proje, cevirmen, baslik, kelime, para_metni(tutar), teslim, durum)

    def form_degerleri(self, satir):
        _, proje_id, _, cevirmen_id, _, baslik, kelime, teslim, durum, _ = satir
        return (proje_id, cevirmen_id, baslik, kelime, teslim, durum)


if __name__ == "__main__":
    onizleme(GorevEkrani, [
        (1, 1, "Gölge Diyarı", 1, "Elif Aydın", "Diyaloglar - Bölüm 1",
         8000, "20.12.2026", "Çeviride", Decimal("3200.00")),
        (2, 1, "Gölge Diyarı", 2, "Can Yıldız", "Menü Metinleri",
         1500, "24.12.2026", "Atandı", Decimal("1125.00")),
    ])
