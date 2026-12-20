"""Özet panosu."""
from datetime import date

import customtkinter as ctk

from uygulama.gui import tema
from uygulama.gui.ortak import (_hucre, hata_goster, hayalet_buton, kart, sayfa_basligi,
                                tablo_olustur)

# Başlık, ikon, açıklama, tıklanınca açılacak rapor
KARTLAR = [
    ("Toplam Proje", "proje", "kayıtlı proje", "Dil çiftleri"),
    ("Devam Eden Proje", "saat", "şu an süren", "Dağıtılmamış kelime"),
    ("Aktif Çevirmen", "kisi", "açık görevi olan", "Çevirmen iş yükü"),
    ("Bekleyen Görev", "gorev", "tamamlanmamış", "Gecikmiş görevler"),
]
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos",
         "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def tarih_yazisi(gun):
    return f"{gun.day} {AYLAR[gun.month - 1]} {gun.year}, {GUNLER[gun.weekday()]}"


def kalan_yazisi(teslim, bugun):
    """Teslim tarihine kalan süre: '3 gün gecikti', 'Bugün', 'Yarın', '5 gün'."""
    if not isinstance(teslim, date):
        return ""
    fark = (teslim - bugun).days
    if fark < 0:
        return f"{-fark} gün gecikti"
    return {0: "Bugün", 1: "Yarın"}.get(fark, f"{fark} gün")


class PanelEkrani(ctk.CTkFrame):
    def __init__(self, master, servis):
        super().__init__(master, fg_color="transparent")
        self.servis = servis
        self.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="kart")
        self.grid_rowconfigure(2, weight=1)

        baslik, _ = sayfa_basligi(self, "Genel bakış", tarih_yazisi(date.today()))
        baslik.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 22))
        hayalet_buton(self, "Yenile", self.yenile, width=96, height=40
                      ).grid(row=0, column=3, sticky="ne")

        # Özet kartları
        self.sayilar = []
        for i, (yazi, ikon_adi, aciklama, rapor) in enumerate(KARTLAR):
            kutu = kart(self)
            kutu.grid(row=1, column=i, sticky="nsew",
                      padx=(0 if i == 0 else 8, 0 if i == 3 else 8), pady=(0, 20))
            kutu.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(kutu, text=tema.ikon(ikon_adi), width=34, height=34,
                         corner_radius=tema.KOSE, fg_color=tema.VURGU_SOFT,
                         text_color=tema.VURGU, font=tema.ikon_yazisi(15)
                         ).grid(row=0, column=0, padx=(20, 12), pady=(20, 0))
            ctk.CTkLabel(kutu, text=yazi, font=tema.yazi(13), text_color=tema.SOLUK, anchor="w"
                         ).grid(row=0, column=1, sticky="w", pady=(20, 0), padx=(0, 16))
            sayi = ctk.CTkLabel(kutu, text="–", font=tema.yazi(34, baslik=True), anchor="w",
                                height=44)
            sayi.grid(row=1, column=0, columnspan=2, sticky="w", padx=20, pady=(14, 0))
            ctk.CTkLabel(kutu, text=aciklama, font=tema.yazi(12), text_color=tema.SILIK,
                         anchor="w", height=16).grid(row=2, column=0, columnspan=2, sticky="w",
                                                     padx=20, pady=(0, 20))
            self.sayilar.append(sayi)
            self._tiklanabilir_yap(kutu, rapor)

        # Yaklaşan teslimler
        liste = kart(self)
        liste.grid(row=2, column=0, columnspan=4, sticky="nsew")
        liste.grid_columnconfigure(0, weight=1)
        liste.grid_rowconfigure(1, weight=1)
        ust = ctk.CTkFrame(liste, fg_color="transparent")
        ust.grid(row=0, column=0, sticky="ew", padx=22, pady=(20, 6))
        ust.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(ust, text="Yaklaşan teslimler", font=tema.yazi(16, baslik=True),
                     anchor="w", height=24).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(ust, text="Gecikmiş ve 14 gün içinde teslimi olan görevler",
                     font=tema.yazi(12), text_color=tema.SOLUK, anchor="w", height=18
                     ).grid(row=1, column=0, sticky="w")
        ctk.CTkLabel(ust, text="●  Gecikmiş", font=tema.yazi(12), text_color=tema.TEHLIKE
                     ).grid(row=0, column=1, rowspan=2, sticky="e")

        cerceve, self.tablo = tablo_olustur(liste, [
            ("Görev", 240), ("Proje", 170), ("Çevirmen", 150),
            ("Teslim", 110), ("Kalan", 120), ("Durum", 110)])
        cerceve.grid(row=1, column=0, sticky="nsew", padx=(10, 8), pady=(0, 10))
        self.bos_mesaj = ctk.CTkLabel(liste, text="Yaklaşan teslim yok.", font=tema.yazi(13),
                                      text_color=tema.SILIK, fg_color=tema.KART)

        self.yenile()

    def _tiklanabilir_yap(self, kutu, rapor):
        """Karta (ve içindeki yazılara) tıklanınca ilgili rapor açılır."""
        def ac(_olay):
            rapor_ac = getattr(self.winfo_toplevel(), "rapor_ac", None)
            if rapor_ac is not None:         # önizlemede ana pencere yok
                rapor_ac(rapor)

        def uzerinde(evet):
            kutu.configure(border_color=tema.VURGU if evet else tema.KENAR)

        for parca in (kutu, *kutu.winfo_children()):
            parca.configure(cursor="hand2")
            parca.bind("<Button-1>", ac)
            parca.bind("<Enter>", lambda _: uzerinde(True))
            parca.bind("<Leave>", lambda _: uzerinde(False))

    def goster(self):
        """Ekrana geri dönüldüğünde özet yeniden hesaplanır."""
        self.yenile()

    def yenile(self):
        if self.servis is None:              # önizleme: veri yok
            return
        # İki çağrı ayrı: biri hata verse de diğeri gösterilsin
        try:
            self.ozet_goster(self.servis.panel_ozeti())
        except Exception as hata:
            hata_goster(self, hata)
        try:
            self.gorevleri_goster(self.servis.yaklasan_gorevler())
        except Exception as hata:
            hata_goster(self, hata)

    def ozet_goster(self, ozet):
        for etiket, deger in zip(self.sayilar, ozet):
            etiket.configure(text=str(deger))

    def gorevleri_goster(self, satirlar):
        """satirlar: (görev, proje, çevirmen, teslim, durum)"""
        self.tablo.delete(*self.tablo.get_children())
        bugun = date.today()
        satirlar = list(satirlar or [])
        for gorev, proje, cevirmen, teslim, durum in satirlar:
            gecikmis = isinstance(teslim, date) and teslim < bugun
            self.tablo.insert("", "end", tags=("gecikmis",) if gecikmis else (), values=[
                _hucre(d) for d in (gorev, proje, cevirmen, teslim,
                                    kalan_yazisi(teslim, bugun), durum)])
        if satirlar:
            self.bos_mesaj.place_forget()
        else:
            self.bos_mesaj.place(relx=0.5, rely=0.55, anchor="center")


if __name__ == "__main__":
    from datetime import timedelta
    tema.uygula("dark")
    pencere = ctk.CTk()
    pencere.title("Önizleme")
    pencere.geometry("1180x720")
    ekran = PanelEkrani(pencere, None)
    ekran.pack(fill="both", expand=True, padx=32, pady=28)
    ekran.ozet_goster((7, 4, 7, 12))
    bugun = date.today()
    ekran.gorevleri_goster([
        ("Menü ve Ayarlar", "Kızıl Kale", "Ece Polat", bugun - timedelta(days=3), "Kontrolde"),
        ("Diyaloglar - Bölüm 1", "Gölge Diyarı", "Elif Aydın", bugun + timedelta(days=1),
         "Çeviride"),
        ("Menü Metinleri", "Gölge Diyarı", "Can Yıldız", bugun + timedelta(days=5), "Atandı"),
    ])
    pencere.mainloop()
