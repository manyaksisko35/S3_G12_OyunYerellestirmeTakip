from datetime import date

import customtkinter as ctk

from uygulama.dogrulama import para_metni
from uygulama.gui import tema
from uygulama.gui.ortak import _hucre, hata_goster, hayalet_buton, kart, metin, tablo_olustur

DURUM_RENKLERI = {
    "Beklemede": tema.SOLUK,
    "Devam Ediyor": tema.VURGU,
    "Tamamlandı": tema.BASARI,
    "İptal": tema.TEHLIKE,
}


def kalan_gun_yazisi(teslim, durum, bugun=None):
    if not isinstance(teslim, date) or durum in ("Tamamlandı", "İptal"):
        return "–"
    fark = (teslim - (bugun or date.today())).days
    if fark < 0:
        return f"{-fark} gün gecikti"
    return {0: "Bugün", 1: "Yarın"}.get(fark, f"{fark} gün")


def sayi_yazisi(deger):
    return f"{int(deger or 0):,}".replace(",", ".")


class ProjeDetayPenceresi(ctk.CTkToplevel):
    def __init__(self, master, servis, proje):
        super().__init__(master)
        self.servis = servis
        (self.proje_id, oyun, _, firma, kaynak, hedef, baslangic, teslim,
         kelime, durum, ilerleme, maliyet) = proje

        self.title(f"{oyun} – Proje Ayrıntısı")
        self.geometry("980x680")
        self.minsize(820, 560)
        self.configure(fg_color=tema.ZEMIN)
        self.transient(master.winfo_toplevel())
        self.bind("<Escape>", lambda _: self.destroy())
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ust = ctk.CTkFrame(self, fg_color="transparent")
        ust.grid(row=0, column=0, sticky="ew", padx=28, pady=(24, 16))
        ust.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(ust, text=oyun, font=tema.yazi(24, baslik=True), anchor="w",
                     height=32).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(ust, text=f"{firma}  ·  {kaynak} → {hedef}", font=tema.yazi(13),
                     text_color=tema.SOLUK, anchor="w", height=20
                     ).grid(row=1, column=0, sticky="w")
        ctk.CTkLabel(ust, text=f"  {durum}  ", font=tema.yazi(12, kalin=True), height=28,
                     corner_radius=tema.KOSE, fg_color=tema.YUZEY,
                     text_color=DURUM_RENKLERI.get(durum, tema.YAZI)
                     ).grid(row=0, column=1, rowspan=2, sticky="e", padx=(0, 10))
        hayalet_buton(ust, "Kapat", self.destroy, width=90, height=36
                      ).grid(row=0, column=2, rowspan=2, sticky="e")

        ozet = kart(self)
        ozet.grid(row=1, column=0, sticky="ew", padx=28, pady=(0, 16))
        ozet.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1, uniform="ozet")
        self.dagitilan = None
        bilgiler = [
            ("Başlangıç", metin(baslangic)),
            ("Teslim", metin(teslim)),
            ("Kalan süre", kalan_gun_yazisi(teslim, durum)),
            ("Toplam kelime", sayi_yazisi(kelime)),
            ("Görevlere dağıtılan", "–"),
            ("Maliyet", para_metni(maliyet) or "–"),
        ]
        for i, (baslik, deger) in enumerate(bilgiler):
            ctk.CTkLabel(ozet, text=baslik, font=tema.yazi(12), text_color=tema.SOLUK,
                         anchor="w", height=18).grid(row=0, column=i, sticky="w",
                                                     padx=(20, 8), pady=(18, 2))
            etiket = ctk.CTkLabel(ozet, text=deger, font=tema.yazi(15, kalin=True),
                                  anchor="w", height=22)
            etiket.grid(row=1, column=i, sticky="w", padx=(20, 8))
            if i == 4:
                self.dagitilan = etiket

        cubuk = ctk.CTkFrame(ozet, fg_color="transparent")
        cubuk.grid(row=2, column=0, columnspan=6, sticky="ew", padx=20, pady=(16, 18))
        cubuk.grid_columnconfigure(0, weight=1)
        oran = max(0, min(100, int(ilerleme or 0)))
        ilerleme_cubugu = ctk.CTkProgressBar(cubuk, height=10, corner_radius=5,
                                             fg_color=tema.YUZEY,
                                             progress_color=tema.BASARI if oran == 100
                                             else tema.VURGU)
        ilerleme_cubugu.set(oran / 100)
        ilerleme_cubugu.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(cubuk, text=f"%{oran} tamamlandı", font=tema.yazi(12),
                     text_color=tema.SOLUK, height=18
                     ).grid(row=0, column=1, sticky="e", padx=(14, 0))

        self.sekmeler = ctk.CTkTabview(self, fg_color=tema.KART, border_width=1,
                                       border_color=tema.KENAR,
                                       corner_radius=tema.KOSE_KART,
                                       segmented_button_selected_color=tema.VURGU,
                                       segmented_button_selected_hover_color=tema.VURGU_KOYU)
        self.sekmeler.grid(row=2, column=0, sticky="nsew", padx=28, pady=(0, 24))
        self.gorev_tablosu = self._sekme("Görevler", [
            ("Görev", 220), ("Çevirmen", 150), ("Kelime", 80), ("Tutar", 110),
            ("Teslim", 100), ("Durum", 100)], "Bu projeye henüz görev atanmamış.")
        self.terim_tablosu = self._sekme("Terimler", [
            ("Kaynak Terim", 200), ("Hedef Terim", 200), ("Açıklama", 300)],
            "Bu projenin sözlüğünde terim yok.")

        self.yukle()
        self.after(60, self.lift)
        self.after(80, self.focus_force)

    def _sekme(self, ad, sutunlar, bos_yazi):
        sekme = self.sekmeler.add(ad)
        sekme.grid_columnconfigure(0, weight=1)
        sekme.grid_rowconfigure(0, weight=1)
        cerceve, tablo = tablo_olustur(sekme, sutunlar)
        cerceve.grid(row=0, column=0, sticky="nsew", padx=(4, 2), pady=(0, 6))
        tablo.bos_mesaj = ctk.CTkLabel(sekme, text=bos_yazi, font=tema.yazi(13),
                                       text_color=tema.SILIK, fg_color=tema.KART)
        return tablo

    def _doldur(self, tablo, satirlar):
        tablo.delete(*tablo.get_children())
        for degerler in satirlar:
            tablo.insert("", "end", values=[_hucre(d) for d in degerler])
        if satirlar:
            tablo.bos_mesaj.place_forget()
        else:
            tablo.bos_mesaj.place(relx=0.5, rely=0.45, anchor="center")

    def gorevleri_goster(self, gorevler):
        satirlar = []
        dagitilan = 0
        for _, _, _, _, cevirmen, baslik, kelime, teslim, durum, tutar in gorevler:
            dagitilan += int(kelime or 0)
            satirlar.append((baslik, cevirmen, kelime, para_metni(tutar), teslim, durum))
        self._doldur(self.gorev_tablosu, satirlar)
        self.dagitilan.configure(text=sayi_yazisi(dagitilan))

    def terimleri_goster(self, terimler):
        satirlar = [(kaynak, hedef, aciklama) for _, _, _, kaynak, hedef, aciklama in terimler]
        self._doldur(self.terim_tablosu, satirlar)

    def yukle(self):
        if self.servis is None:
            return
        try:
            self.gorevleri_goster(self.servis.gorev_listele(self.proje_id))
            self.terimleri_goster(self.servis.terim_listele(self.proje_id))
        except Exception as hata:
            hata_goster(self, hata)


if __name__ == "__main__":
    from datetime import timedelta
    from decimal import Decimal
    tema.uygula("dark")
    kok = ctk.CTk()
    kok.withdraw()
    bugun = date.today()
    pencere = ProjeDetayPenceresi(kok, None, (
        1, "Gölge Diyarı", 1, "Pixel Forge", "İngilizce", "Türkçe",
        bugun - timedelta(days=20), bugun + timedelta(days=26), 60000, "Devam Ediyor", 40,
        Decimal("16500.00")))
    pencere.gorevleri_goster([
        (1, 1, "Gölge Diyarı", 1, "Elif Aydın", "Diyaloglar - Bölüm 1", 15000,
         bugun + timedelta(days=4), "Tamamlandı", Decimal("4500")),
        (2, 1, "Gölge Diyarı", 2, "Burak Şahin", "Menü Metinleri", 8000,
         bugun + timedelta(days=9), "Çeviride", Decimal("2400")),
    ])
    pencere.terimleri_goster([
        (1, 1, "Gölge Diyarı", "Shadow Realm", "Gölge Diyarı", "Oyunun adı, çevrilmez"),
    ])
    pencere.protocol("WM_DELETE_WINDOW", kok.destroy)
    kok.mainloop()
