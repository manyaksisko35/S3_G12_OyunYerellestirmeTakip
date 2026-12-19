"""Özet panosu."""
import os
import sys

# Dosya tek başına çalıştırılabilsin (önizleme) diye proje kökünü yola ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.ortak import hata_goster, metin, tablo_olustur, tablo_stili  # noqa: E402

import customtkinter as ctk  # noqa: E402

KARTLAR = ["Toplam Proje", "Devam Eden Proje", "Aktif Çevirmen", "Bekleyen Görev"]


class PanelEkrani(ctk.CTkFrame):
    def __init__(self, master, servis):
        super().__init__(master, fg_color="transparent")
        self.servis = servis
        self.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="kart")
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(self, text="Panel", font=ctk.CTkFont(size=24, weight="bold")
                     ).grid(row=0, column=0, sticky="w", pady=(0, 12))
        ctk.CTkButton(self, text="Yenile", width=100, command=self.yenile
                      ).grid(row=0, column=3, sticky="e", pady=(0, 12))

        # Özet kartları
        self.sayilar = []
        for i, baslik in enumerate(KARTLAR):
            kart = ctk.CTkFrame(self, corner_radius=12)
            kart.grid(row=1, column=i, sticky="nsew",
                      padx=(0 if i == 0 else 6, 0 if i == 3 else 6))
            ctk.CTkLabel(kart, text=baslik, text_color=("gray30", "gray70")
                         ).pack(padx=16, pady=(16, 0))
            sayi = ctk.CTkLabel(kart, text="-",
                                font=ctk.CTkFont(size=36, weight="bold"))
            sayi.pack(padx=16, pady=(4, 16))
            self.sayilar.append(sayi)

        ctk.CTkLabel(self, text="Teslim Tarihi Yaklaşan Görevler",
                     font=ctk.CTkFont(size=16, weight="bold")
                     ).grid(row=2, column=0, columnspan=4, sticky="w", pady=(20, 8))
        tablo_stili()
        cerceve, self.tablo = tablo_olustur(self, [
            ("Görev", 220), ("Proje", 160), ("Çevirmen", 160),
            ("Teslim", 100), ("Durum", 100)])
        cerceve.grid(row=3, column=0, columnspan=4, sticky="nsew")

        self.yenile()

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
        toplam, devam, aktif, bekleyen = ozet
        for etiket, deger in zip(self.sayilar, (toplam, devam, aktif, bekleyen)):
            etiket.configure(text=metin(deger))

    def gorevleri_goster(self, satirlar):
        self.tablo.delete(*self.tablo.get_children())
        for satir in satirlar or []:
            self.tablo.insert("", "end", values=[metin(d) for d in satir])


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    pencere = ctk.CTk()
    pencere.title("Önizleme")
    pencere.geometry("1000x650")
    ekran = PanelEkrani(pencere, None)
    ekran.pack(fill="both", expand=True, padx=16, pady=16)
    ekran.ozet_goster((8, 3, 5, 12))
    ekran.gorevleri_goster([
        ("Diyaloglar - Bölüm 1", "Gölge Diyarı", "Elif Aydın", "20.12.2026", "Çeviride"),
        ("Menü Metinleri", "Gölge Diyarı", "Can Yıldız", "24.12.2026", "Atandı"),
    ])
    pencere.mainloop()
