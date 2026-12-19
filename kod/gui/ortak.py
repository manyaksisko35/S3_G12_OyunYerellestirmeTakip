import time
from tkinter import messagebox, ttk

import customtkinter as ctk

from sabitler import DILLER  # noqa: F401  (ekranlar buradan içe aktarır)

ARAMA_GECIKMESI = 300        # ms: yazma bitince bu kadar bekleyip sorgu atılır
HATA_TEKRAR_SURESI = 3       # sn: aynı sistem hatası bu süre içinde tekrar gösterilmez
_son_hata = {"mesaj": None, "zaman": 0.0}


#Mesajlar
def bilgi(pencere, mesaj):
    messagebox.showinfo("Başarılı", mesaj, parent=pencere)


def uyari(pencere, mesaj):
    messagebox.showwarning("Uyarı", mesaj, parent=pencere)


def onay(pencere, mesaj):
    return messagebox.askyesno("Onay", mesaj, parent=pencere)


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


#Yardımcılar
def metin(deger):
    """Servisten gelen değeri ekranda gösterilecek metne çevirir."""
    if deger is None:
        return ""
    if hasattr(deger, "strftime"):          # date / datetime
        return deger.strftime("%d.%m.%Y")
    return str(deger)


#Tablo
def tablo_stili():
    """Treeview'i o anki açık/koyu temaya göre boyar."""
    koyu = ctk.get_appearance_mode() == "Dark"
    zemin = "#2b2b2b" if koyu else "#ffffff"
    yazi = "#e6e6e6" if koyu else "#1f1f1f"
    baslik = "#1f1f1f" if koyu else "#dbe2ea"
    secili = "#1f6aa5" if koyu else "#3b8ed0"

    stil = ttk.Style()
    stil.theme_use("clam")
    stil.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])  # kenarlıksız
    stil.configure("Treeview", background=zemin, fieldbackground=zemin,
                   foreground=yazi, rowheight=30, borderwidth=0,
                   font=("Segoe UI", 11))
    stil.configure("Treeview.Heading", background=baslik, foreground=yazi,
                   relief="flat", padding=(6, 8), font=("Segoe UI", 11, "bold"))
    stil.map("Treeview", background=[("selected", secili)],
             foreground=[("selected", "#ffffff")])
    stil.map("Treeview.Heading", background=[("active", baslik)])


def tablo_olustur(master, sutunlar):
    """sutunlar: [(başlık, genişlik), ...] -> (çerçeve, treeview)"""
    cerceve = ctk.CTkFrame(master)
    cerceve.grid_columnconfigure(0, weight=1)
    cerceve.grid_rowconfigure(0, weight=1)

    idler = [f"s{i}" for i in range(len(sutunlar))]
    tablo = ttk.Treeview(cerceve, columns=idler, show="headings",
                         selectmode="browse")
    for sutun_id, (baslik, genislik) in zip(idler, sutunlar):
        tablo.heading(sutun_id, text=baslik, anchor="w")
        tablo.column(sutun_id, width=genislik, minwidth=genislik,
                     stretch=True, anchor="w")

    dikey = ctk.CTkScrollbar(cerceve, command=tablo.yview)
    yatay = ctk.CTkScrollbar(cerceve, orientation="horizontal",
                             command=tablo.xview)
    tablo.configure(yscrollcommand=dikey.set, xscrollcommand=yatay.set)

    tablo.grid(row=0, column=0, sticky="nsew", padx=(6, 0), pady=(6, 0))
    dikey.grid(row=0, column=1, sticky="ns", padx=2, pady=(6, 0))
    yatay.grid(row=1, column=0, sticky="ew", padx=(6, 0), pady=2)
    return cerceve, tablo


#Form satırları
def _etiket(master, yazi):
    ctk.CTkLabel(master, text=yazi, anchor="w").pack(fill="x", padx=8, pady=(8, 0))


class Girdi(ctk.CTkEntry):
    """Etiketli metin kutusu."""

    def __init__(self, master, etiket, ipucu=""):
        _etiket(master, etiket)
        super().__init__(master, placeholder_text=ipucu)
        self.pack(fill="x", padx=8)

    def deger(self):
        return self.get().strip()

    def ayarla(self, yeni):
        self.delete(0, "end")
        if metin(yeni):
            self.insert(0, metin(yeni))
        elif self.focus_get() is not self._entry:
            self._activate_placeholder()     # ipucu yazısı geri gelsin


class Secim(ctk.CTkComboBox):
    """Etiketli, sabit seçenekli combobox (dil, durum)."""

    def __init__(self, master, etiket, secenekler):
        _etiket(master, etiket)
        super().__init__(master, values=list(secenekler), state="readonly")
        self.set("")
        self.pack(fill="x", padx=8)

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


#CRUD iskeleti
class CrudEkrani(ctk.CTkFrame):
    BASLIK = ""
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
        tablo_stili()
        cerceve, self.tablo = tablo_olustur(self, self.SUTUNLAR)
        cerceve.grid(row=1, column=1, sticky="nsew")
        self.tablo.bind("<<TreeviewSelect>>", self._satir_secildi)

        self.secenekleri_yukle()
        self.yenile()

    #Düzen
    def _ust_bolum(self):
        ust = ctk.CTkFrame(self, fg_color="transparent")
        ust.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        ctk.CTkLabel(ust, text=self.BASLIK,
                     font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")

        self.arama = ctk.StringVar()
        self._arama_zamanlayici = None
        arama_kutusu = ctk.CTkEntry(ust, textvariable=self.arama, width=220)
        arama_kutusu.pack(side="right")
        arama_kutusu.bind("<Return>", self._aramayi_calistir)   # Enter: hemen ara
        ctk.CTkLabel(ust, text="Ara:").pack(side="right", padx=8)
        self.arama.trace_add("write", lambda *_: self._aramayi_planla())

        if self.PROJE_FILTRESI:
            self.filtre = ctk.CTkComboBox(ust, width=220, state="readonly",
                                          values=["Tümü"],
                                          command=lambda _: self.yenile())
            self.filtre.set("Tümü")
            self.filtre.pack(side="right", padx=(0, 16))
            ctk.CTkLabel(ust, text="Proje:").pack(side="right", padx=8)
            self._filtre_idleri = {"Tümü": None}

    def _form_bolumu(self):
        sol = ctk.CTkFrame(self)
        sol.grid(row=1, column=0, sticky="ns", padx=(0, 12))
        sol.grid_rowconfigure(0, weight=1)

        form = ctk.CTkScrollableFrame(sol, width=250, fg_color="transparent")
        form.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        self.form_olustur(form)

        butonlar = ctk.CTkFrame(sol, fg_color="transparent")
        butonlar.grid(row=1, column=0, sticky="ew", padx=8, pady=8)
        butonlar.grid_columnconfigure((0, 1), weight=1)
        tanimlar = [("Ekle", self.ekle, None), ("Güncelle", self.guncelle, None),
                    ("Sil", self.sil, "#b23b3b"), ("Temizle", self.temizle, "gray40")]
        for i, (yazi, komut, renk) in enumerate(tanimlar):
            buton = ctk.CTkButton(butonlar, text=yazi, width=110, command=komut)
            if renk:
                buton.configure(fg_color=renk, hover_color="gray30")
            buton.grid(row=i // 2, column=i % 2, padx=4, pady=4, sticky="ew")

    #Alt sınıfların değiştirdiği metotlar
    def form_olustur(self, form):
        raise NotImplementedError

    def tablo_degerleri(self, satir):
        return satir[1:]

    def form_degerleri(self, satir):
        return satir[1:]

    def secenekleri_yukle(self):
        pass

    #Servis çağrıları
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

    #Arama (yazma bitince tek sorgu)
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
        for satir in satirlar or []:
            degerler = [metin(d) for d in self.tablo_degerleri(satir)]
            kimlik = self.tablo.insert("", "end", values=degerler)
            self.satirlar[kimlik] = satir
            if secili is not None and satir[0] == secili:
                self.secili_id = secili
                self.tablo.selection_set(kimlik)
                self.tablo.see(kimlik)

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

    def _islem(self, islem, argumanlar, basari_mesaji):
        """Ekle/güncelle/sil için ortak try/except ve sonrası."""
        if self.servis is None:
            uyari(self, "Servis bağlı değil (önizleme modu).")
            return
        try:
            getattr(self.servis, f"{self.AD}_{islem}")(*argumanlar)
        except Exception as hata:
            hata_goster(self, hata)          # form silinmez, düzeltilebilir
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
        self._islem("guncelle", [self.secili_id, *degerler], "Kayıt güncellendi.")

    def sil(self):
        if self.secili_id is None:
            uyari(self, "Silmek için tablodan bir kayıt seçin.")
            return
        if onay(self, "Seçili kayıt silinsin mi?"):
            self._islem("sil", [self.secili_id], "Kayıt silindi.")

    def temizle(self):
        self.secili_id = None
        self.focus_set()
        for alan in self.alanlar:
            alan.ayarla(None)
        self.tablo.selection_remove(*self.tablo.selection())


#Önizleme
def onizleme(ekran_sinifi, ornek_satirlar):
    """Bir ekranı servissiz, örnek satırlarla tek başına açar."""
    ctk.set_appearance_mode("dark")
    pencere = ctk.CTk()
    pencere.title("Önizleme")
    pencere.geometry("1100x700")
    ekran = ekran_sinifi(pencere, None)
    ekran.pack(fill="both", expand=True, padx=16, pady=16)
    ekran.satirlari_goster(ornek_satirlar)
    pencere.mainloop()
