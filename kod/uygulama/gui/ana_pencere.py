"""Ana pencere: sol menü + içerik alanı."""
from tkinter import TclError

import customtkinter as ctk

from uygulama.gui import tema
from uygulama.gui.cevirmen_ekrani import CevirmenEkrani
from uygulama.gui.gorev_ekrani import GorevEkrani
from uygulama.gui.musteri_ekrani import MusteriEkrani
from uygulama.gui.ortak import hata_goster, tablo_stili
from uygulama.gui.panel_ekrani import PanelEkrani
from uygulama.gui.proje_ekrani import ProjeEkrani
from uygulama.gui.rapor_ekrani import RaporEkrani
from uygulama.gui.sozluk_ekrani import SozlukEkrani

# Menü adı -> (ekran sınıfı, ikon)
EKRANLAR = {
    "Panel": (PanelEkrani, "panel"),
    "Projeler": (ProjeEkrani, "proje"),
    "Görevler": (GorevEkrani, "gorev"),
    "Çevirmenler": (CevirmenEkrani, "cevirmen"),
    "Müşteriler": (MusteriEkrani, "musteri"),
    "Terim Sözlüğü": (SozlukEkrani, "sozluk"),
    "Raporlar": (RaporEkrani, "rapor"),
}
TEMALAR = {"Açık": "light", "Koyu": "dark"}


class MenuOgesi(ctk.CTkFrame):
    """İkon + yazıdan oluşan, tıklanabilir menü satırı."""

    def __init__(self, master, yazi, ikon_adi, komut):
        super().__init__(master, height=40, corner_radius=tema.KOSE,
                         fg_color="transparent", cursor="hand2")
        self.komut = komut
        self.aktif = False
        self.grid_propagate(False)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.ikon = ctk.CTkLabel(self, text=tema.ikon(ikon_adi), width=22,
                                 font=tema.ikon_yazisi(16), text_color=tema.SOLUK)
        self.ikon.grid(row=0, column=0, padx=(12, 10))
        self.yazi = ctk.CTkLabel(self, text=yazi, anchor="w", font=tema.yazi(13),
                                 text_color=tema.SOLUK)
        self.yazi.grid(row=0, column=1, sticky="w")

        for parca in (self, self.ikon, self.yazi):
            parca.bind("<Button-1>", lambda _: self.komut())
            parca.bind("<Enter>", lambda _: self._uzerinde(True))
            parca.bind("<Leave>", lambda _: self._uzerinde(False))

    def _uzerinde(self, evet):
        if not self.aktif:
            self.configure(fg_color=tema.YUZEY if evet else "transparent")

    def aktif_yap(self, aktif):
        self.aktif = aktif
        self.configure(fg_color=tema.VURGU_SOFT if aktif else "transparent")
        self.ikon.configure(text_color=tema.VURGU if aktif else tema.SOLUK)
        self.yazi.configure(text_color=tema.VURGU if aktif else tema.SOLUK,
                            font=tema.yazi(13, kalin=aktif))


class AnaPencere(ctk.CTk):
    def __init__(self, servis=None):
        mod = tema.kayitli_mod()
        tema.uygula(mod)
        super().__init__()
        self.servis = servis
        self.ekran = None
        self.ekranlar = {}                   # ad -> kurulmuş ekran

        self.title("Oyun Yerelleştirme Proje Takip Sistemi")
        self.geometry("1280x780")
        self.minsize(1080, 640)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._menu_olustur()
        ctk.CTkFrame(self, width=1, corner_radius=0, fg_color=tema.KENAR
                     ).grid(row=0, column=1, sticky="ns")
        self.ekran_ac("Panel")
        self.after(0, self._buyut)

    def _buyut(self):
        try:
            self.state("zoomed")
        except TclError:
            try:
                self.attributes("-zoomed", True)
            except TclError:
                pass

    def _menu_olustur(self):
        menu = ctk.CTkFrame(self, width=236, corner_radius=0, fg_color=tema.MENU)
        menu.grid(row=0, column=0, sticky="nsew")
        menu.grid_propagate(False)
        menu.grid_columnconfigure(0, weight=1)

        # Logo + uygulama adı
        marka = ctk.CTkFrame(menu, fg_color="transparent")
        marka.grid(row=0, column=0, sticky="ew", padx=20, pady=(26, 30))
        ctk.CTkLabel(marka, text=tema.ikon("kure"), width=36, height=36,
                     corner_radius=tema.KOSE, fg_color=tema.VURGU, text_color=tema.VURGU_YAZI,
                     font=tema.ikon_yazisi(17)).grid(row=0, column=0, rowspan=2, padx=(0, 12))
        ctk.CTkLabel(marka, text="Yerelleştirme", font=tema.yazi(15, baslik=True),
                     height=20, anchor="w").grid(row=0, column=1, sticky="sw")
        ctk.CTkLabel(marka, text="Proje Takip Sistemi", font=tema.yazi(12),
                     text_color=tema.SOLUK, height=16, anchor="w").grid(row=1, column=1, sticky="nw")

        ctk.CTkLabel(menu, text="MENÜ", font=tema.yazi(11, kalin=True), text_color=tema.SILIK,
                     anchor="w").grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 6))

        self.ogeler = {}
        for i, (ad, (_, ikon_adi)) in enumerate(EKRANLAR.items(), start=2):
            oge = MenuOgesi(menu, ad, ikon_adi, lambda a=ad: self.ekran_ac(a))
            oge.grid(row=i, column=0, sticky="ew", padx=12, pady=2)
            self.ogeler[ad] = oge

        bos_satir = len(EKRANLAR) + 2
        menu.grid_rowconfigure(bos_satir, weight=1)   # tema seçiciyi alta iter

        ctk.CTkLabel(menu, text="GÖRÜNÜM", font=tema.yazi(11, kalin=True), text_color=tema.SILIK,
                     anchor="w").grid(row=bos_satir + 1, column=0, sticky="ew", padx=24, pady=(0, 6))
        self.tema_secici = ctk.CTkSegmentedButton(
            menu, values=list(TEMALAR), height=34, font=tema.yazi(12),
            command=lambda secim: self.tema_ayarla(TEMALAR[secim]))
        self.tema_secici.set("Koyu" if ctk.get_appearance_mode() == "Dark" else "Açık")
        self.tema_secici.grid(row=bos_satir + 2, column=0, sticky="ew", padx=20, pady=(0, 22))

    def ekran_ac(self, ad):
        """Ekranlar ilk açılışta bir kez kurulur, sonra saklanır. Geri
        dönüldüğünde yeniden çizilmez; yalnızca verileri yenilenir (goster)."""
        for isim, oge in self.ogeler.items():
            oge.aktif_yap(isim == ad)
        if self.ekran is not None:
            self.ekran.grid_remove()
        if ad in self.ekranlar:
            self.ekran = self.ekranlar[ad]
            self.ekran.goster()
        else:
            self.ekran = self.ekranlar[ad] = EKRANLAR[ad][0](self, self.servis)
        self.ekran.grid(row=0, column=2, sticky="nsew", padx=32, pady=(28, 28))

    def rapor_ac(self, ad):
        """Raporlar ekranını açıp istenen raporu seçer (paneldeki kartlar için)."""
        self.ekran_ac("Raporlar")
        self.ekran.rapor_goster(ad)

    def tema_ayarla(self, mod):
        ctk.set_appearance_mode(mod)
        tema.modu_kaydet(mod)                # sonraki açılışta aynı temayla başlasın
        self.tema_secici.set("Koyu" if ctk.get_appearance_mode() == "Dark" else "Açık")
        tablo_stili()                        # ttk tablo customtkinter dışında

    def report_callback_exception(self, exc, val, tb):
        """Beklenmeyen arayüz hataları da uygulamayı düşürmeden gösterilir."""
        hata_goster(self, val)
