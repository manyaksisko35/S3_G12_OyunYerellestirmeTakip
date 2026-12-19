"""Ana pencere: sol menü + içerik alanı."""
import customtkinter as ctk

from uygulama.gui.cevirmen_ekrani import CevirmenEkrani
from uygulama.gui.gorev_ekrani import GorevEkrani
from uygulama.gui.musteri_ekrani import MusteriEkrani
from uygulama.gui.ortak import hata_goster, tablo_stili
from uygulama.gui.panel_ekrani import PanelEkrani
from uygulama.gui.proje_ekrani import ProjeEkrani
from uygulama.gui.sozluk_ekrani import SozlukEkrani

EKRANLAR = {
    "Panel": PanelEkrani,
    "Projeler": ProjeEkrani,
    "Görevler": GorevEkrani,
    "Çevirmenler": CevirmenEkrani,
    "Müşteriler": MusteriEkrani,
    "Terim Sözlüğü": SozlukEkrani,
}


class AnaPencere(ctk.CTk):
    def __init__(self, servis=None):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        super().__init__()
        self.servis = servis
        self.ekran = None
        self.ekranlar = {}                   # ad -> kurulmuş ekran

        self.title("Oyun Yerelleştirme Proje Takip Sistemi")
        self.geometry("1200x720")
        self.minsize(1000, 600)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._menu_olustur()
        self.ekran_ac("Panel")

    def _menu_olustur(self):
        menu = ctk.CTkFrame(self, width=210, corner_radius=0)
        menu.grid(row=0, column=0, sticky="nsew")
        menu.grid_propagate(False)
        menu.grid_columnconfigure(0, weight=1)
        menu.grid_rowconfigure(len(EKRANLAR) + 1, weight=1)   # anahtarı alta iter

        ctk.CTkLabel(menu, text="Oyun Yerelleştirme\nProje Takip",
                     font=ctk.CTkFont(size=17, weight="bold")
                     ).grid(row=0, column=0, padx=12, pady=(24, 24))

        self.butonlar = {}
        for i, ad in enumerate(EKRANLAR, start=1):
            buton = ctk.CTkButton(menu, text=ad, anchor="w", height=38,
                                  fg_color="transparent",
                                  text_color=("gray10", "gray90"),
                                  hover_color=("gray75", "gray30"),
                                  command=lambda a=ad: self.ekran_ac(a))
            buton.grid(row=i, column=0, sticky="ew", padx=10, pady=3)
            self.butonlar[ad] = buton

        self.tema = ctk.CTkSwitch(menu, text="Koyu Tema", command=self._tema_degistir)
        self.tema.select()
        self.tema.grid(row=len(EKRANLAR) + 2, column=0, padx=16, pady=20, sticky="w")

    def ekran_ac(self, ad):
        """Ekranlar ilk açılışta bir kez kurulur, sonra saklanır. Geri
        dönüldüğünde yeniden çizilmez; yalnızca verileri yenilenir (goster)."""
        for isim, buton in self.butonlar.items():
            aktif = isim == ad
            buton.configure(fg_color=("#3b8ed0", "#1f6aa5") if aktif else "transparent",
                            text_color="white" if aktif else ("gray10", "gray90"))
        if self.ekran is not None:
            self.ekran.grid_remove()
        if ad in self.ekranlar:
            self.ekran = self.ekranlar[ad]
            self.ekran.goster()
        else:
            self.ekran = self.ekranlar[ad] = EKRANLAR[ad](self, self.servis)
        self.ekran.grid(row=0, column=1, sticky="nsew", padx=16, pady=16)

    def _tema_degistir(self):
        ctk.set_appearance_mode("dark" if self.tema.get() else "light")
        tablo_stili()

    def report_callback_exception(self, exc, val, tb):
        """Beklenmeyen arayüz hataları da uygulamayı düşürmeden gösterilir."""
        hata_goster(self, val)
