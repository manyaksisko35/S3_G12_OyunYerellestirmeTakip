"""Proje ekranı."""
import os
import sys

# Dosya tek başına çalıştırılabilsin (önizleme) diye proje kökünü yola ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.ortak import DILLER, CrudEkrani, Girdi, KayitSecim, Secim, onizleme  # noqa: E402


DURUMLAR = ["Beklemede", "Devam Ediyor", "Tamamlandı", "İptal"]


class ProjeEkrani(CrudEkrani):
    BASLIK = "Projeler"
    AD = "proje"
    SUTUNLAR = [("Oyun Adı", 150), ("Müşteri", 130), ("Kaynak", 90), ("Hedef", 90),
                ("Başlangıç", 95), ("Teslim", 95), ("Kelime", 80),
                ("Durum", 110), ("İlerleme", 80)]

    def form_olustur(self, form):
        oyun = Girdi(form, "Oyun Adı")
        self.musteri = KayitSecim(form, "Müşteri")
        self.alanlar = [
            oyun,
            self.musteri,
            Secim(form, "Kaynak Dil", DILLER),
            Secim(form, "Hedef Dil", DILLER),
            Girdi(form, "Başlangıç Tarihi", "GG.AA.YYYY"),
            Girdi(form, "Teslim Tarihi", "GG.AA.YYYY"),
            Girdi(form, "Toplam Kelime Sayısı"),
            Secim(form, "Durum", DURUMLAR),
        ]

    def secenekleri_yukle(self):
        self.musteri.doldur(self.secenek_al("musteri_secenekleri"))

    def tablo_degerleri(self, satir):
        (_, oyun, _, musteri, kaynak, hedef, baslangic, teslim,
         kelime, durum, ilerleme) = satir
        yuzde = "" if ilerleme is None else f"%{ilerleme}"
        return (oyun, musteri, kaynak, hedef, baslangic, teslim, kelime, durum, yuzde)

    def form_degerleri(self, satir):
        (_, oyun, musteri_id, _, kaynak, hedef, baslangic, teslim,
         kelime, durum, _) = satir
        return (oyun, musteri_id, kaynak, hedef, baslangic, teslim, kelime, durum)


if __name__ == "__main__":
    onizleme(ProjeEkrani, [
        (1, "Gölge Diyarı", 1, "Pixel Forge", "İngilizce", "Türkçe",
         "01.12.2026", "15.01.2027", 45000, "Devam Ediyor", 40),
        (2, "Star Runner", 2, "Nova Games", "İngilizce", "Almanca",
         "10.12.2026", "01.02.2027", 12000, "Beklemede", 0),
    ])
