"""Ekranların ortak parçaları: mesajlar, tablo, form alanları, CRUD iskeleti."""
import time
from tkinter import TclError, font as tkfont, messagebox, ttk

import customtkinter as ctk

from uygulama.gui import tema

ARAMA_GECIKMESI = 300        # ms: yazma bitince bu kadar bekleyip sorgu atılır
HATA_TEKRAR_SURESI = 3       # sn: aynı sistem hatası bu süre içinde tekrar gösterilmez
BILDIRIM_SURESI = 2600       # ms: köşe bildiriminin ekranda kalma süresi
_son_hata = {"mesaj": None, "zaman": 0.0}


# Mesajlar
def bildirim(pencere, mesaj, tur="basari"):
    """Pencerenin sağ alt köşesinde kısa süre görünen bildirim."""
    kok = pencere.winfo_toplevel()
    onceki = getattr(kok, "_bildirim", None)
    if onceki is not None and onceki.winfo_exists():
        onceki.destroy()

    ikon_adi, renk = {"basari": ("tamam", tema.BASARI),
                      "uyari": ("uyari", tema.UYARI)}[tur]
    kutu = ctk.CTkFrame(kok, fg_color=tema.KART, border_width=1, border_color=tema.KENAR_GUCLU,
                        corner_radius=12)
    ctk.CTkLabel(kutu, text=tema.ikon(ikon_adi), font=tema.ikon_yazisi(15),
                 text_color=renk, width=18).pack(side="left", padx=(16, 10), pady=14)
    ctk.CTkLabel(kutu, text=mesaj, font=tema.yazi(13)).pack(side="left", padx=(0, 18), pady=14)
    kutu.place(relx=1.0, rely=1.0, x=-28, y=-28, anchor="se")
    kutu.lift()
    kok._bildirim = kutu
    kutu.after(BILDIRIM_SURESI, lambda: kutu.winfo_exists() and kutu.destroy())


def bilgi(pencere, mesaj):
    bildirim(pencere, mesaj, "basari")


def uyari(pencere, mesaj):
    bildirim(pencere, mesaj, "uyari")


def onay(pencere, mesaj, baslik="Kaydı sil", evet_yazisi="Sil"):
    """Uygulamanın görünümünde, Evet/Vazgeç soran küçük pencere."""
    kok = pencere.winfo_toplevel()
    dialog = ctk.CTkToplevel(kok)
    dialog.title(baslik)
    dialog.resizable(False, False)
    dialog.transient(kok)
    sonuc = {"evet": False}

    def kapat(evet):
        sonuc["evet"] = evet
        dialog.grab_release()
        dialog.destroy()

    kutu = ctk.CTkFrame(dialog, fg_color="transparent")
    kutu.pack(fill="both", expand=True, padx=26, pady=(24, 22))
    ctk.CTkLabel(kutu, text=baslik, font=tema.yazi(17, baslik=True), anchor="w"
                 ).pack(fill="x")
    ctk.CTkLabel(kutu, text=mesaj, font=tema.yazi(13), text_color=tema.SOLUK, anchor="w",
                 justify="left", wraplength=340).pack(fill="x", pady=(6, 22))
    butonlar = ctk.CTkFrame(kutu, fg_color="transparent")
    butonlar.pack(fill="x")
    ctk.CTkButton(butonlar, text=evet_yazisi, width=96, height=36, font=tema.yazi(13, kalin=True),
                  fg_color=tema.TEHLIKE, hover_color=tema.TEHLIKE, command=lambda: kapat(True)
                  ).pack(side="right")
    hayalet_buton(butonlar, "Vazgeç", lambda: kapat(False), width=96).pack(side="right", padx=(0, 8))

    dialog.bind("<Escape>", lambda _: kapat(False))
    dialog.bind("<Return>", lambda _: kapat(True))
    dialog.protocol("WM_DELETE_WINDOW", lambda: kapat(False))

    # Ana pencerenin ortasına yerleştir
    dialog.update_idletasks()
    genislik, yukseklik = 400, dialog.winfo_reqheight()
    x = kok.winfo_rootx() + (kok.winfo_width() - genislik) // 2
    y = kok.winfo_rooty() + (kok.winfo_height() - yukseklik) // 3
    dialog.geometry(f"{genislik}x{yukseklik}+{x}+{y}")
    dialog.after(50, dialog.lift)
    dialog.grab_set()
    dialog.focus_force()
    kok.wait_window(dialog)
    return sonuc["evet"]


def hata_goster(pencere, hata):
    mesaj = str(hata) or type(hata).__name__
    if isinstance(hata, ValueError):
        messagebox.showerror("Doğrulama Hatası", mesaj, parent=pencere)
        return
    # Bağlantı kopukken bir ekran birkaç sorgu atar; aynı hata tek pencerede kalsın
    simdi = time.monotonic()
    if mesaj == _son_hata["mesaj"] and simdi - _son_hata["zaman"] < HATA_TEKRAR_SURESI:
        return
    messagebox.showerror("Hata", mesaj, parent=pencere)
    _son_hata.update(mesaj=mesaj, zaman=time.monotonic())   # pencere kapanınca say


# Yardımcılar
def metin(deger):
    """Servisten gelen değeri ekranda gösterilecek metne çevirir."""
    if deger is None:
        return ""
    if hasattr(deger, "strftime"):          # date / datetime
        return deger.strftime("%d.%m.%Y")
    return str(deger)


def kart(master, **ayarlar):
    """İnce kenarlıklı, yuvarlak köşeli yüzey."""
    return ctk.CTkFrame(master, fg_color=tema.KART, border_width=1, border_color=tema.KENAR,
                        corner_radius=tema.KOSE_KART, **ayarlar)


def hayalet_buton(master, yazi, komut, tehlikeli=False, **ayarlar):
    """Kenarlıklı, dolgusuz ikincil düğme."""
    ayarlar.setdefault("height", 38)
    return ctk.CTkButton(
        master, text=yazi, command=komut, fg_color="transparent", border_width=1,
        border_color=tema.TEHLIKE if tehlikeli else tema.KENAR_GUCLU,
        text_color=tema.TEHLIKE if tehlikeli else tema.YAZI,
        hover_color=tema.TEHLIKE_SOFT if tehlikeli else tema.YUZEY,
        font=tema.yazi(13), **ayarlar)


def sayfa_basligi(master, baslik, aciklama):
    """Başlık + altında soluk açıklama; (çerçeve, açıklama etiketi) döndürür."""
    kutu = ctk.CTkFrame(master, fg_color="transparent")
    ctk.CTkLabel(kutu, text=baslik, font=tema.yazi(26, baslik=True), anchor="w",
                 height=34).pack(anchor="w")
    alt = ctk.CTkLabel(kutu, text=aciklama, font=tema.yazi(13), text_color=tema.SOLUK,
                       anchor="w", height=20)
    alt.pack(anchor="w")
    return kutu, alt


# Tablo
_tablolar = []               # tema değişince etiket renkleri güncellensin


def tablo_stili():
    """ttk tablosunu o anki açık/koyu temaya göre boyar."""
    zemin, yazi, soluk = tema.renk(tema.KART), tema.renk(tema.YAZI), tema.renk(tema.SOLUK)
    aile = tema._aileleri_coz()
    kalin = aile["metin_kalin"] or aile["metin"]

    stil = ttk.Style()
    stil.theme_use("clam")
    stil.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])   # kenarlıksız
    stil.configure("Treeview", background=zemin, fieldbackground=zemin, foreground=yazi,
                   rowheight=40, borderwidth=0, relief="flat", font=(aile["metin"], 10))
    stil.configure("Treeview.Heading", background=zemin, foreground=soluk, relief="flat",
                   borderwidth=0, padding=(4, 10), font=(kalin, 9))
    stil.map("Treeview", background=[("selected", tema.renk(tema.VURGU_SOFT))],
             foreground=[("selected", yazi)])
    stil.map("Treeview.Heading", background=[("active", zemin)], relief=[("active", "flat")])

    for tablo in list(_tablolar):
        try:
            canli = tablo.winfo_exists()
        except TclError:                     # ait olduğu pencere kapanmış
            canli = False
        if not canli:
            _tablolar.remove(tablo)
            continue
        tablo.tag_configure("uzerinde", background=tema.renk(tema.YUZEY))
        tablo.tag_configure("gecikmis", foreground=tema.renk(tema.TEHLIKE))


def _hucre(deger):
    """Tablo hücresi: sol boşluk + binlik ayraç (23000 -> 23.000)."""
    if isinstance(deger, int) and not isinstance(deger, bool) and abs(deger) >= 1000:
        return f"  {deger:,}".replace(",", ".")
    return f"  {metin(deger)}"


class Tablo(ttk.Treeview):
    BOSLUK = 26
    EN_DAR = 60
    EN_GENIS = 420

    def __init__(self, master, sutunlar, **ayarlar):
        self.idler = [f"s{i}" for i in range(len(sutunlar))]
        super().__init__(master, columns=self.idler, **ayarlar)
        self.sutunlar = sutunlar
        self.yatay = None
        self._planli = None
        for sutun_id, (baslik, genislik) in zip(self.idler, sutunlar):
            self.heading(sutun_id, text=f"  {baslik.upper()}", anchor="w")
            self.column(sutun_id, width=genislik, minwidth=self.EN_DAR, stretch=False,
                        anchor="w")
        self.bind("<Configure>", lambda _: self.sigdir_planla(), add="+")

    def insert(self, *args, **kwargs):
        kimlik = super().insert(*args, **kwargs)
        self.sigdir_planla()
        return kimlik

    def delete(self, *items):
        super().delete(*items)
        self.sigdir_planla()

    def sigdir_planla(self):
        if self._planli is None:
            self._planli = self.after_idle(self.sigdir)

    def _yazi_tipleri(self):
        stil = ttk.Style()
        return (tkfont.Font(font=stil.lookup("Treeview", "font") or "TkDefaultFont"),
                tkfont.Font(font=stil.lookup("Treeview.Heading", "font") or "TkHeadingFont"))

    def _gereken_genislikler(self):
        hucre, baslik = self._yazi_tipleri()
        gerekenler = [baslik.measure(self.heading(i, "text")) for i in self.idler]
        for satir in self.get_children():
            for sira, deger in enumerate(self.item(satir, "values")):
                if sira < len(gerekenler):
                    gerekenler[sira] = max(gerekenler[sira], hucre.measure(str(deger)))
        return [min(self.EN_GENIS, max(self.EN_DAR, g + self.BOSLUK)) for g in gerekenler]

    def sigdir(self):
        self._planli = None
        try:
            alan = self.winfo_width()
        except TclError:
            return
        if alan <= 1:
            return
        gerekenler = self._gereken_genislikler()
        toplam = sum(gerekenler)
        if toplam <= alan:
            agirliklar = [genislik for _, genislik in self.sutunlar]
            artan = alan - toplam
            genislikler = [g + artan * a // sum(agirliklar)
                           for g, a in zip(gerekenler, agirliklar)]
            genislikler[-1] += alan - sum(genislikler)
        else:
            genislikler = gerekenler
        for sutun_id, genislik in zip(self.idler, genislikler):
            self.column(sutun_id, width=genislik)
        if self.yatay is not None:
            if toplam > alan:
                self.yatay.grid()
            else:
                self.yatay.grid_remove()
                self.xview_moveto(0)


def tablo_olustur(master, sutunlar):
    """sutunlar: [(başlık, genişlik), ...] -> (çerçeve, treeview)"""
    cerceve = ctk.CTkFrame(master, fg_color="transparent")
    cerceve.grid_columnconfigure(0, weight=1)
    cerceve.grid_rowconfigure(0, weight=1)

    tablo = Tablo(cerceve, sutunlar, show="headings", selectmode="browse")
    dikey = ctk.CTkScrollbar(cerceve, command=tablo.yview, width=12)
    yatay = ctk.CTkScrollbar(cerceve, command=tablo.xview, height=12, orientation="horizontal")
    tablo.configure(yscrollcommand=dikey.set, xscrollcommand=yatay.set)
    tablo.grid(row=0, column=0, sticky="nsew")
    dikey.grid(row=0, column=1, sticky="ns", padx=(4, 0))
    yatay.grid(row=1, column=0, sticky="ew", pady=(4, 0))
    yatay.grid_remove()
    tablo.yatay = yatay

    # Fare üzerindeki satırı hafifçe vurgula
    durum = {"satir": None}

    def isaretle(satir):
        onceki = durum["satir"]
        if onceki == satir:
            return
        if onceki and tablo.exists(onceki):
            tablo.item(onceki, tags=[e for e in tablo.item(onceki, "tags") if e != "uzerinde"])
        durum["satir"] = satir
        if satir and satir not in tablo.selection():
            tablo.item(satir, tags=[*tablo.item(satir, "tags"), "uzerinde"])

    tablo.bind("<Motion>", lambda olay: isaretle(tablo.identify_row(olay.y)), add="+")
    tablo.bind("<Leave>", lambda _: isaretle(None), add="+")
    tablo.bind("<<TreeviewSelect>>", lambda _: isaretle(None), add="+")
    tablo.bind("<Shift-MouseWheel>",
               lambda olay: tablo.xview_scroll(-1 if olay.delta > 0 else 1, "units"), add="+")

    _tablolar.append(tablo)
    tablo_stili()
    return cerceve, tablo


# Form satırları
def _etiket(master, yazi):
    ctk.CTkLabel(master, text=yazi, anchor="w", font=tema.yazi(12), text_color=tema.SOLUK,
                 height=18).pack(fill="x", padx=4, pady=(10, 4))


class Girdi(ctk.CTkEntry):
    """Etiketli metin kutusu."""

    def __init__(self, master, etiket, ipucu=""):
        _etiket(master, etiket)
        super().__init__(master, placeholder_text=ipucu, height=tema.GIRDI_YUKSEKLIK,
                         font=tema.yazi(13))
        self.pack(fill="x", padx=4)
        # Odaktayken kenar vurgu rengini alsın
        self.bind("<FocusIn>", lambda _: self.configure(border_color=tema.VURGU), add="+")
        self.bind("<FocusOut>", lambda _: self.configure(border_color=tema.KENAR_GUCLU), add="+")

    def deger(self):
        return self.get().strip()

    def ayarla(self, yeni):
        self.delete(0, "end")
        if metin(yeni):
            self.insert(0, metin(yeni))
        elif self.focus_get() is not self._entry:
            self._activate_placeholder()     # ipucu yazısı geri gelsin


def cerceveli_kutu(master, **ayarlar):
    """Açılır kutuyu saran kenarlıklı çerçeve. Açılır kutunun kendi kenarı ok
    bölmesinin altında kaldığı için kenar bu çerçeveden çizilir."""
    return ctk.CTkFrame(master, fg_color=tema.KART, border_width=1,
                        border_color=tema.KENAR_GUCLU, corner_radius=tema.KOSE, **ayarlar)


class Secim(ctk.CTkComboBox):
    """Etiketli, sabit seçenekli combobox (dil, durum)."""

    def __init__(self, master, etiket, secenekler):
        _etiket(master, etiket)
        kutu = cerceveli_kutu(master)
        kutu.pack(fill="x", padx=4)
        super().__init__(kutu, values=list(secenekler), state="readonly", border_width=0,
                         height=tema.GIRDI_YUKSEKLIK - 6, corner_radius=6,
                         font=tema.yazi(13), dropdown_font=tema.yazi(13))
        self.set("")
        self.pack(fill="x", padx=(5, 6), pady=3)   # çerçevenin kenar ve köşelerine binmesin

    def deger(self):
        return self.get()

    def ayarla(self, yeni):
        self.set(metin(yeni))


def ad_haritasi(kayitlar, baslangic=None):
    """[(id, ad), ...] -> {görünen ad: id}; aynı adlar '(#id)' ile ayrılır."""
    harita = dict(baslangic or {})
    for kayit_id, ad in kayitlar:
        ad = str(ad)
        if ad in harita:
            ad = f"{ad} (#{kayit_id})"
        harita[ad] = kayit_id
    return harita


class KayitSecim(Secim):
    """(id, görünen_ad) listesiyle çalışan combobox; deger() id döndürür."""

    def __init__(self, master, etiket):
        super().__init__(master, etiket, [])
        self._idler = {}                     # görünen ad -> id

    def doldur(self, kayitlar):
        """Listeyi yeniler; seçili kayıt hâlâ varsa seçili kalır."""
        onceki = self.deger()
        self._idler = ad_haritasi(kayitlar)
        self.configure(values=list(self._idler))
        self.ayarla(onceki)

    def deger(self):
        return self._idler.get(self.get())

    def ayarla(self, kayit_id):
        for ad, mevcut_id in self._idler.items():
            if mevcut_id == kayit_id:
                self.set(ad)
                return
        self.set("")


# CRUD iskeleti
class CrudEkrani(ctk.CTkFrame):
    BASLIK = ""
    ACIKLAMA = ""                            # başlığın altındaki kısa tanım
    AD = ""
    SUTUNLAR = []
    PROJE_FILTRESI = False

    def __init__(self, master, servis):
        super().__init__(master, fg_color="transparent")
        self.servis = servis
        self.secili_id = None
        self.satirlar = {}                   # tablo satır kimliği -> ham satır
        self.alanlar = []
        self.filtre = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._ust_bolum()
        self._form_bolumu()
        self._tablo_bolumu()

        self.secenekleri_yukle()
        self.yenile()

    # Düzen
    def _ust_bolum(self):
        ust = ctk.CTkFrame(self, fg_color="transparent")
        ust.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 22))
        ust.grid_columnconfigure(0, weight=1)
        baslik, self.sayac = sayfa_basligi(ust, self.BASLIK, self.ACIKLAMA)
        baslik.grid(row=0, column=0, sticky="w")

        # Arama kutusu: ikon + kenarlıksız girdi, odakta vurgulu kenar
        self.arama = ctk.StringVar()
        self._arama_zamanlayici = None
        arama_kutu = ctk.CTkFrame(ust, fg_color=tema.KART, border_width=1,
                                  border_color=tema.KENAR_GUCLU, corner_radius=tema.KOSE,
                                  height=40, width=260)
        arama_kutu.grid(row=0, column=2, sticky="e")
        arama_kutu.grid_propagate(False)
        arama_kutu.grid_columnconfigure(1, weight=1)
        arama_kutu.grid_rowconfigure(0, weight=1)
        ctk.CTkLabel(arama_kutu, text=tema.ikon("ara"), font=tema.ikon_yazisi(13),
                     text_color=tema.SILIK, width=16).grid(row=0, column=0, padx=(14, 4))
        arama_girdisi = ctk.CTkEntry(arama_kutu, textvariable=self.arama, border_width=0,
                                     fg_color="transparent", height=32, font=tema.yazi(13),
                                     placeholder_text="Ara…")
        arama_girdisi.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        arama_girdisi.bind("<Return>", self._aramayi_calistir)   # Enter: hemen ara

        # textvariable kullanan girdi ipucu yazısı göstermez; ipucu ayrı etiket
        ipucu = ctk.CTkLabel(arama_kutu, text="Ara…", font=tema.yazi(13), text_color=tema.SILIK,
                             fg_color=tema.KART, anchor="w", height=24, cursor="xterm")
        ipucu.bind("<Button-1>", lambda _: arama_girdisi.focus_set())

        odakta = {"evet": False}

        def ipucu_guncelle():
            if odakta["evet"] or self.arama.get():
                ipucu.place_forget()
            else:
                ipucu.place(x=38, rely=0.5, anchor="w")

        def odak(var):
            odakta["evet"] = var
            arama_kutu.configure(border_color=tema.VURGU if var else tema.KENAR_GUCLU)
            ipucu_guncelle()

        def yazildi(*_):
            ipucu_guncelle()
            self._aramayi_planla()

        arama_girdisi.bind("<FocusIn>", lambda _: odak(True), add="+")
        arama_girdisi.bind("<FocusOut>", lambda _: odak(False), add="+")
        self.arama.trace_add("write", yazildi)
        ipucu_guncelle()

        if self.PROJE_FILTRESI:
            filtre_kutu = cerceveli_kutu(ust)
            filtre_kutu.grid(row=0, column=1, sticky="e", padx=(0, 10))
            self.filtre = ctk.CTkComboBox(filtre_kutu, width=220, height=34, state="readonly",
                                          values=["Tümü"], font=tema.yazi(13), border_width=0,
                                          corner_radius=6,
                                          dropdown_font=tema.yazi(13),
                                          command=lambda _: self.yenile())
            self.filtre.set("Tümü")
            self.filtre.pack(padx=(5, 6), pady=3)
            self._filtre_idleri = {"Tümü": None}

    def _form_bolumu(self):
        sol = kart(self, width=300)
        sol.grid(row=1, column=0, sticky="nsew", padx=(0, 20))
        sol.grid_propagate(False)
        sol.grid_columnconfigure(0, weight=1)
        sol.grid_rowconfigure(2, weight=1)

        ust = ctk.CTkFrame(sol, fg_color="transparent")
        ust.grid(row=0, column=0, sticky="ew", padx=22, pady=(18, 12))
        self.form_basligi = ctk.CTkLabel(ust, text="", font=tema.yazi(16, baslik=True),
                                         anchor="w", height=24)
        self.form_basligi.pack(fill="x")
        self.form_aciklamasi = ctk.CTkLabel(ust, text="", font=tema.yazi(12),
                                            text_color=tema.SOLUK, anchor="w", height=18)
        self.form_aciklamasi.pack(fill="x")
        ctk.CTkFrame(sol, height=1, corner_radius=0, fg_color=tema.KENAR
                     ).grid(row=1, column=0, sticky="ew", padx=1)

        form = ctk.CTkScrollableFrame(sol, fg_color="transparent",
                                      scrollbar_button_color=tema.KENAR,
                                      scrollbar_button_hover_color=tema.KENAR_GUCLU)
        form.grid(row=2, column=0, sticky="nsew", padx=(14, 6), pady=(0, 4))
        self.form_olustur(form)

        self.form_hatasi = ctk.CTkLabel(sol, text="", font=tema.yazi(12), anchor="w",
                                        justify="left", wraplength=242, corner_radius=8,
                                        fg_color=tema.TEHLIKE_SOFT, text_color=tema.TEHLIKE)

        self.butonlar = ctk.CTkFrame(sol, fg_color="transparent")
        self.butonlar.grid(row=4, column=0, sticky="ew", padx=22, pady=(10, 22))
        self.butonlar.grid_columnconfigure((0, 1), weight=1, uniform="buton")
        birincil = dict(height=40, font=tema.yazi(13, kalin=True))
        self.b_ekle = ctk.CTkButton(self.butonlar, text="Ekle", command=self.ekle, **birincil)
        self.b_temizle = hayalet_buton(self.butonlar, "Temizle", self.temizle)
        self.b_guncelle = ctk.CTkButton(self.butonlar, text="Değişiklikleri kaydet",
                                        command=self.guncelle, **birincil)
        self.b_vazgec = hayalet_buton(self.butonlar, "Yeni kayıt", self.temizle)
        self.b_sil = hayalet_buton(self.butonlar, "Sil", self.sil, tehlikeli=True)
        self._mod_ayarla()

    def _tablo_bolumu(self):
        sag = kart(self)
        sag.grid(row=1, column=1, sticky="nsew")
        sag.grid_columnconfigure(0, weight=1)
        sag.grid_rowconfigure(0, weight=1)
        cerceve, self.tablo = tablo_olustur(sag, self.SUTUNLAR)
        cerceve.grid(row=0, column=0, sticky="nsew", padx=(10, 8), pady=(8, 8))
        self.tablo.bind("<<TreeviewSelect>>", self._satir_secildi, add="+")
        self.bos_mesaj = ctk.CTkLabel(sag, text="", font=tema.yazi(13), text_color=tema.SILIK,
                                      fg_color=tema.KART)

    def _mod_ayarla(self):
        """Formu 'yeni kayıt' veya 'düzenleme' moduna göre düzenler."""
        for buton in (self.b_ekle, self.b_temizle, self.b_guncelle, self.b_vazgec, self.b_sil):
            buton.grid_remove()
        if self.secili_id is None:
            self.form_basligi.configure(text="Yeni kayıt")
            self.form_aciklamasi.configure(text="Bilgileri girip kaydı ekleyin.")
            self.b_ekle.grid(row=0, column=0, columnspan=2, sticky="ew")
            self.b_temizle.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        else:
            self.form_basligi.configure(text="Kaydı düzenle")
            self.form_aciklamasi.configure(text="Değişiklikleri kaydedin veya kaydı silin.")
            self.b_guncelle.grid(row=0, column=0, columnspan=2, sticky="ew")
            self.b_vazgec.grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=(8, 0))
            self.b_sil.grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=(8, 0))

    def _hata_goster(self, mesaj):
        if mesaj:
            self.form_hatasi.configure(text=f"  {mesaj}  ")
            self.form_hatasi.grid(row=3, column=0, sticky="ew", padx=22, pady=(8, 0), ipady=8)
        else:
            self.form_hatasi.grid_remove()

    # Alt sınıfların değiştirdiği metotlar
    def form_olustur(self, form):
        raise NotImplementedError

    def tablo_degerleri(self, satir):
        return satir[1:]

    def form_degerleri(self, satir):
        return satir[1:]

    def secenekleri_yukle(self):
        pass

    # Servis çağrıları
    def secenek_al(self, metot_adi):
        """(id, ad) listesini servisten alır; hata olursa boş liste."""
        if self.servis is None:
            return []
        try:
            return list(getattr(self.servis, metot_adi)())
        except Exception as hata:
            hata_goster(self, hata)
            return []

    def filtre_doldur(self, kayitlar):
        """Proje filtresini yeniler; seçili proje silinmişse 'Tümü'ne döner."""
        onceki = self._filtre_idleri.get(self.filtre.get())
        self._filtre_idleri = ad_haritasi(kayitlar, {"Tümü": None})
        self.filtre.configure(values=list(self._filtre_idleri))
        secili_ad = next((ad for ad, kayit_id in self._filtre_idleri.items()
                          if kayit_id == onceki), "Tümü")
        self.filtre.set(secili_ad)

    def goster(self):
        """Ekrana geri dönüldüğünde: seçim listeleri ve tablo güncellenir.
        Form ve arama kutusundaki yazılar korunur."""
        self.secenekleri_yukle()
        self.yenile()

    # Arama (yazma bitince tek sorgu)
    def _aramayi_planla(self):
        self._aramayi_iptal_et()
        self._arama_zamanlayici = self.after(ARAMA_GECIKMESI, self._aramayi_calistir)

    def _aramayi_iptal_et(self):
        if self._arama_zamanlayici is not None:
            self.after_cancel(self._arama_zamanlayici)
            self._arama_zamanlayici = None

    def _aramayi_calistir(self, _olay=None):
        self._aramayi_iptal_et()
        self.yenile()

    def destroy(self):
        self._aramayi_iptal_et()             # kapanmış ekranda sorgu çalışmasın
        super().destroy()

    def yenile(self):
        if self.servis is None:              # önizleme: veri yok
            return
        try:
            aranan = self.arama.get().strip()
            ek = []
            if self.PROJE_FILTRESI:
                ek = [self._filtre_idleri.get(self.filtre.get())]
            if aranan:
                satirlar = getattr(self.servis, f"{self.AD}_ara")(aranan, *ek)
            else:
                satirlar = getattr(self.servis, f"{self.AD}_listele")(*ek)
            self.satirlari_goster(satirlar)
        except Exception as hata:
            hata_goster(self, hata)

    def satirlari_goster(self, satirlar):
        """Tabloyu doldurur; seçili kayıt yeni listede varsa seçili kalır."""
        self.tablo.delete(*self.tablo.get_children())
        self.satirlar = {}
        secili, self.secili_id = self.secili_id, None
        satirlar = list(satirlar or [])
        for satir in satirlar:
            degerler = [_hucre(d) for d in self.tablo_degerleri(satir)]
            kimlik = self.tablo.insert("", "end", values=degerler)
            self.satirlar[kimlik] = satir
            if secili is not None and satir[0] == secili:
                self.secili_id = secili
                self.tablo.selection_set(kimlik)
                self.tablo.see(kimlik)

        aranan = self.arama.get().strip()
        self.sayac.configure(text=f"{self.ACIKLAMA}  ·  {len(satirlar)} kayıt")
        if satirlar:
            self.bos_mesaj.place_forget()
        else:
            self.bos_mesaj.configure(text="Aramayla eşleşen kayıt yok." if aranan
                                     else "Henüz kayıt yok. Soldaki formdan ekleyebilirsiniz.")
            self.bos_mesaj.place(relx=0.5, rely=0.5, anchor="center")
        if secili is not None and self.secili_id is None:
            self._mod_ayarla()               # seçili kayıt listeden çıktı

    def _satir_secildi(self, _olay=None):
        secim = self.tablo.selection()
        if not secim or secim[0] not in self.satirlar:
            return
        if self.satirlar[secim[0]][0] == self.secili_id:
            return                           # zaten formda; yazılanların üstüne yazma
        try:
            satir = self.satirlar[secim[0]]
            for alan, deger in zip(self.alanlar, self.form_degerleri(satir)):
                alan.ayarla(deger)
            self.secili_id = satir[0]
        except Exception as hata:
            self.secili_id = None
            hata_goster(self, hata)
        self._hata_goster(None)
        self._mod_ayarla()

    def _islem(self, islem, argumanlar, basari_mesaji):
        """Ekle/güncelle/sil için ortak try/except ve sonrası."""
        if self.servis is None:
            uyari(self, "Servis bağlı değil (önizleme modu).")
            return
        try:
            getattr(self.servis, f"{self.AD}_{islem}")(*argumanlar)
        except ValueError as hata:
            self._hata_goster(str(hata))     # form silinmez, düzeltilebilir
            return
        except Exception as hata:
            hata_goster(self, hata)
            return
        bilgi(self, basari_mesaji)
        self.temizle()
        self.yenile()

    def ekle(self):
        self._islem("ekle", [a.deger() for a in self.alanlar], "Kayıt eklendi.")

    def guncelle(self):
        if self.secili_id is None:
            uyari(self, "Güncellemek için tablodan bir kayıt seçin.")
            return
        degerler = [a.deger() for a in self.alanlar]
        self._islem("guncelle", [self.secili_id, *degerler], "Değişiklikler kaydedildi.")

    def sil(self):
        if self.secili_id is None:
            uyari(self, "Silmek için tablodan bir kayıt seçin.")
            return
        if onay(self, "Seçili kayıt kalıcı olarak silinecek. Bu işlem geri alınamaz."):
            self._islem("sil", [self.secili_id], "Kayıt silindi.")

    def temizle(self):
        self.secili_id = None
        self.focus_set()
        for alan in self.alanlar:
            alan.ayarla(None)
        self.tablo.selection_remove(*self.tablo.selection())
        self._hata_goster(None)
        self._mod_ayarla()


# Önizleme
def onizleme(ekran_sinifi, ornek_satirlar):
    """Bir ekranı servissiz, örnek satırlarla tek başına açar."""
    tema.uygula("dark")
    pencere = ctk.CTk()
    pencere.title("Önizleme")
    pencere.geometry("1180x720")
    ekran = ekran_sinifi(pencere, None)
    ekran.pack(fill="both", expand=True, padx=32, pady=28)
    ekran.satirlari_goster(ornek_satirlar)
    pencere.mainloop()
