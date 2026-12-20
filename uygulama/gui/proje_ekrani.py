"""Proje ekranı."""
from decimal import Decimal

from uygulama.dogrulama import para_metni
from uygulama.gui.ortak import CrudEkrani, Girdi, KayitSecim, Secim, onizleme
from uygulama.gui.proje_detay import ProjeDetayPenceresi
from uygulama.sabitler import DILLER, PROJE_DURUMLARI as DURUMLAR


class ProjeEkrani(CrudEkrani):
    BASLIK = "Projeler"
    ACIKLAMA = "Yerelleştirme projeleri · ayrıntı için çift tıklayın"
    AD = "proje"
    SUTUNLAR = [("Oyun Adı", 150), ("Müşteri", 125), ("Dil", 165), ("Teslim", 90),
                ("Kelime", 70), ("Maliyet", 105), ("Durum", 105), ("İlerleme", 75)]

    def __init__(self, master, servis):
        super().__init__(master, servis)
        self.detay = None
        self.tablo.bind("<Double-1>", self.detay_ac, add="+")
        self.tablo.bind("<Return>", self.detay_ac, add="+")

    def detay_ac(self, olay=None):
        if olay is not None and olay.type == "4" and \
                self.tablo.identify_region(olay.x, olay.y) != "cell":
            return
        kimlik = next(iter(self.tablo.selection()), "")
        if kimlik not in self.satirlar:
            return
        if self.detay is not None and self.detay.winfo_exists():
            self.detay.destroy()
        self.detay = ProjeDetayPenceresi(self, self.servis, self.satirlar[kimlik])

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
        (_, oyun, _, musteri, kaynak, hedef, _, teslim,
         kelime, durum, ilerleme, maliyet) = satir
        yuzde = "" if ilerleme is None else f"%{ilerleme}"
        return (oyun, musteri, f"{kaynak} → {hedef}", teslim, kelime,
                para_metni(maliyet), durum, yuzde)

    def form_degerleri(self, satir):
        (_, oyun, musteri_id, _, kaynak, hedef, baslangic, teslim,
         kelime, durum, _, _) = satir
        return (oyun, musteri_id, kaynak, hedef, baslangic, teslim, kelime, durum)


if __name__ == "__main__":
    onizleme(ProjeEkrani, [
        (1, "Gölge Diyarı", 1, "Pixel Forge", "İngilizce", "Türkçe",
         "01.12.2026", "15.01.2027", 45000, "Devam Ediyor", 40,
         Decimal("16500.00")),
        (2, "Star Runner", 2, "Nova Games", "İngilizce", "Almanca",
         "10.12.2026", "01.02.2027", 12000, "Beklemede", 0,
         Decimal("0")),
    ])
