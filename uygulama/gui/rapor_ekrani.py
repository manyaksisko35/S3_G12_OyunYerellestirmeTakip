from decimal import Decimal

import customtkinter as ctk

from uygulama.gui import tema
from uygulama.gui.ortak import (_hucre, cerceveli_kutu, hata_goster, hayalet_buton, kart,
                                sayfa_basligi, tablo_olustur)

RAPORLAR = {
    "Gecikmiş görevler": (
        "rapor_gecikmis_gorevler",
        "Teslim tarihi geçmiş, tamamlanmamış görevler",
        [("Görev", 230), ("Proje", 170), ("Çevirmen", 150), ("Teslim", 110),
         ("Gecikme (gün)", 120), ("Durum", 110)],
        "Gecikmiş görev yok."),
    "Çevirmen iş yükü": (
        "rapor_cevirmen_is_yuku",
        "Her çevirmenin tamamlanmamış görev ve kelime sayısı",
        [("Çevirmen", 200), ("Dil Çifti", 200), ("Bekleyen Görev", 140),
         ("Bekleyen Kelime", 140)],
        "Kayıtlı çevirmen yok."),
    "Çevirmen performansı": (
        "rapor_cevirmen_performansi",
        "Çevirmen başına tamamlanan görev ve kelime",
        [("Çevirmen", 200), ("Dil Çifti", 200), ("Tamamlanan Görev", 140),
         ("Tamamlanan Kelime", 140)],
        "Henüz tamamlanmış görev yok."),
    "Müşteri özeti": (
        "rapor_musteri_ozeti",
        "Müşteri başına proje sayısı ve toplam kelime",
        [("Firma", 240), ("Proje", 110), ("Devam Eden", 110), ("Toplam Kelime", 140)],
        "Kayıtlı müşteri yok."),
    "Dil çiftleri": (
        "rapor_dil_cifti_ozeti",
        "Dil çiftine göre proje sayısı ve kelime (iptal edilenler hariç)",
        [("Dil Çifti", 240), ("Proje", 120), ("Toplam Kelime", 140)],
        "Kayıtlı proje yok."),
    "Dağıtılmamış kelime": (
        "rapor_dagitilmamis_kelime",
        "Süren projelerde görevlere henüz dağıtılmamış kelime",
        [("Oyun", 200), ("Dil Çifti", 190), ("Toplam", 110), ("Dağıtılan", 110),
         ("Kalan", 110)],
        "Bütün kelimeler görevlere dağıtılmış."),
    "Boştaki çevirmenler": (
        "rapor_bostaki_cevirmenler",
        "Şu an açık görevi olmayan çevirmenler",
        [("Çevirmen", 190), ("Dil Çifti", 190), ("Deneyim (yıl)", 110), ("E-posta", 220)],
        "Bütün çevirmenlerin açık görevi var."),
}


class RaporEkrani(ctk.CTkFrame):
    def __init__(self, master, servis):
        super().__init__(master, fg_color="transparent")
        self.servis = servis
        self.tablolar = {}
        self.secili = next(iter(RAPORLAR))
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ust = ctk.CTkFrame(self, fg_color="transparent")
        ust.grid(row=0, column=0, sticky="ew", pady=(0, 22))
        ust.grid_columnconfigure(0, weight=1)
        baslik, _ = sayfa_basligi(ust, "Raporlar", "Proje, görev ve çevirmen istatistikleri")
        baslik.grid(row=0, column=0, sticky="w")

        secim_kutu = cerceveli_kutu(ust)
        secim_kutu.grid(row=0, column=1, sticky="e", padx=(0, 10))
        self.secim = ctk.CTkComboBox(secim_kutu, width=240, height=34, state="readonly",
                                     values=list(RAPORLAR), font=tema.yazi(13),
                                     border_width=0, corner_radius=6,
                                     dropdown_font=tema.yazi(13), command=self.rapor_sec)
        self.secim.set(self.secili)
        self.secim.pack(padx=(5, 6), pady=3)
        hayalet_buton(ust, "Yenile", self.yenile, width=96, height=40
                      ).grid(row=0, column=2, sticky="e")

        self.icerik = kart(self)
        self.icerik.grid(row=1, column=0, sticky="nsew")
        self.icerik.grid_columnconfigure(0, weight=1)
        self.icerik.grid_rowconfigure(1, weight=1)

        bilgi = ctk.CTkFrame(self.icerik, fg_color="transparent")
        bilgi.grid(row=0, column=0, sticky="ew", padx=22, pady=(20, 6))
        bilgi.grid_columnconfigure(0, weight=1)
        self.rapor_basligi = ctk.CTkLabel(bilgi, text="", font=tema.yazi(16, baslik=True),
                                          anchor="w", height=24)
        self.rapor_basligi.grid(row=0, column=0, sticky="w")
        self.rapor_aciklamasi = ctk.CTkLabel(bilgi, text="", font=tema.yazi(12),
                                             text_color=tema.SOLUK, anchor="w", height=18)
        self.rapor_aciklamasi.grid(row=1, column=0, sticky="w")
        self.sayac = ctk.CTkLabel(bilgi, text="", font=tema.yazi(12), text_color=tema.SOLUK)
        self.sayac.grid(row=0, column=1, rowspan=2, sticky="e")

        self.bos_mesaj = ctk.CTkLabel(self.icerik, text="", font=tema.yazi(13),
                                      text_color=tema.SILIK, fg_color=tema.KART)

        self.rapor_sec(self.secili)

    def _tablo(self, ad):
        if ad not in self.tablolar:
            cerceve, tablo = tablo_olustur(self.icerik, RAPORLAR[ad][2])
            self.tablolar[ad] = (cerceve, tablo)
        return self.tablolar[ad]

    def rapor_sec(self, ad):
        if self.secili in self.tablolar:
            self.tablolar[self.secili][0].grid_remove()
        self.secili = ad
        _, aciklama, _, _ = RAPORLAR[ad]
        self.rapor_basligi.configure(text=ad)
        self.rapor_aciklamasi.configure(text=aciklama)
        cerceve, _ = self._tablo(ad)
        cerceve.grid(row=1, column=0, sticky="nsew", padx=(10, 8), pady=(0, 10))
        self.bos_mesaj.lift()
        self.yenile()

    def goster(self):
        self.yenile()

    def yenile(self):
        if self.servis is None:
            return
        try:
            satirlar = getattr(self.servis, RAPORLAR[self.secili][0])()
        except Exception as hata:
            hata_goster(self, hata)
            return
        self.satirlari_goster(satirlar)

    def satirlari_goster(self, satirlar):
        _, tablo = self._tablo(self.secili)
        tablo.delete(*tablo.get_children())
        satirlar = list(satirlar or [])
        gecikme = self.secili == "Gecikmiş görevler"
        for satir in satirlar:
            tablo.insert("", "end", tags=("gecikmis",) if gecikme else (),
                         values=[_hucre(self._sayi(d)) for d in satir])
        self.sayac.configure(text=f"{len(satirlar)} satır")
        if satirlar:
            self.bos_mesaj.place_forget()
        else:
            self.bos_mesaj.configure(text=RAPORLAR[self.secili][3])
            self.bos_mesaj.place(relx=0.5, rely=0.55, anchor="center")

    @staticmethod
    def _sayi(deger):
        if isinstance(deger, Decimal) and deger == deger.to_integral_value():
            return int(deger)
        return deger


if __name__ == "__main__":
    from datetime import date, timedelta
    tema.uygula("dark")
    pencere = ctk.CTk()
    pencere.title("Önizleme")
    pencere.geometry("1180x720")
    ekran = RaporEkrani(pencere, None)
    ekran.pack(fill="both", expand=True, padx=32, pady=28)
    bugun = date.today()
    ekran.satirlari_goster([
        ("Menü ve Ayarlar", "Kızıl Kale", "Ece Polat", bugun - timedelta(days=3), 3,
         "Kontrolde"),
        ("Ara Sahneler", "Gölge Diyarı", "Elif Aydın", bugun - timedelta(days=1), 1,
         "Çeviride"),
    ])
    pencere.mainloop()
