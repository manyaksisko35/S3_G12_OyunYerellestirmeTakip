"""Görsel tema: renkler, yazı tipleri, ikonlar.

Renkler (açık, koyu) çiftleridir; customtkinter tema değişince doğru olanı
kendisi seçer. ttk tablosu gibi customtkinter dışındaki parçalar için
`renk()` o anki temanın değerini döndürür.
"""
import json
import os
import tkinter.font as tkfont

import customtkinter as ctk

# Kullanıcı tercihleri (tema) proje kökünde saklanır; git'e girmez
AYAR_DOSYASI = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "ayarlar.json")
MODLAR = ("light", "dark")

# Renk paleti (açık, koyu)
ZEMIN = ("#F5F5F7", "#0E0F12")          # pencere arka planı
MENU = ("#FBFBFC", "#131418")           # sol menü
KART = ("#FFFFFF", "#17181D")           # kart / panel yüzeyi
YUZEY = ("#F3F4F6", "#1F2128")          # girdi, üzerine gelme
KENAR = ("#E6E7EB", "#262830")          # ince çizgiler
KENAR_GUCLU = ("#D4D6DC", "#33363F")    # girdi kenarı
YAZI = ("#0F1115", "#ECEDEF")
SOLUK = ("#6B7280", "#8B8F98")          # ikincil yazı
SILIK = ("#9CA3AF", "#5E626B")          # ipucu, bölüm başlığı
VURGU = ("#4F46E5", "#7B7EF6")          # indigo
VURGU_KOYU = ("#4338CA", "#6669E8")     # vurgu üzerine gelme
VURGU_SOFT = ("#EEF0FF", "#22234A")     # seçili menü / satır
VURGU_YAZI = ("#FFFFFF", "#FFFFFF")
TEHLIKE = ("#DC2626", "#F26B6B")
TEHLIKE_SOFT = ("#FEF2F2", "#2A1719")
BASARI = ("#16A34A", "#4ADE80")
UYARI = ("#D97706", "#F5B14C")

KOSE = 10                               # standart köşe yuvarlaklığı
KOSE_KART = 14
GIRDI_YUKSEKLIK = 36

# Segoe Fluent Icons (Windows 11) karakterleri
IKONLAR = {
    "panel": "\uE80F", "proje": "\uE8B7", "gorev": "\uE9D5", "cevirmen": "\uE716",
    "musteri": "\uE821", "sozluk": "\uE82D", "ara": "\uE721", "yenile": "\uE72C",
    "ekle": "\uE710", "tamam": "\uE73E", "uyari": "\uE7BA", "kure": "\uE774",
    "gunes": "\uE706", "ay": "\uE708", "saat": "\uE823", "kisi": "\uE77B",
    "rapor": "\uE9D2",
}

_aileler = {}


def _aile_bul(*adaylar):
    mevcut = set(tkfont.families())
    for aday in adaylar:
        if aday in mevcut:
            return aday
    return None


def _aileleri_coz():
    """Yazı tipi aileleri Tk penceresi oluştuktan sonra bir kez seçilir."""
    if _aileler:
        return _aileler
    _aileler["metin"] = _aile_bul("Segoe UI Variable Text", "Segoe UI") or "TkDefaultFont"
    _aileler["metin_kalin"] = _aile_bul("Segoe UI Variable Text Semibold", "Segoe UI Semibold")
    _aileler["baslik"] = _aile_bul("Segoe UI Variable Display Semib", "Segoe UI Semibold")
    _aileler["ikon"] = _aile_bul("Segoe Fluent Icons", "Segoe MDL2 Assets")
    return _aileler


def yazi(boyut=13, kalin=False, baslik=False):
    """Uygulamanın yazı tipi. Yarı kalın aile yoksa normal aile kalın yazılır."""
    aileler = _aileleri_coz()
    if baslik and aileler["baslik"]:
        return ctk.CTkFont(family=aileler["baslik"], size=boyut)
    if kalin:
        if aileler["metin_kalin"]:
            return ctk.CTkFont(family=aileler["metin_kalin"], size=boyut)
        return ctk.CTkFont(family=aileler["metin"], size=boyut, weight="bold")
    return ctk.CTkFont(family=aileler["metin"], size=boyut)


def ikon_yazisi(boyut=16):
    aile = _aileleri_coz()["ikon"]
    return ctk.CTkFont(family=aile, size=boyut) if aile else yazi(boyut)


def ikon(ad):
    """İkon karakteri; ikon yazı tipi yoksa boş metin (yalnızca yazı görünür)."""
    return IKONLAR[ad] if _aileleri_coz()["ikon"] else ""


def renk(cift):
    """(açık, koyu) çiftinden o anki temanın rengi (ttk ve Tk için)."""
    return cift[1] if ctk.get_appearance_mode() == "Dark" else cift[0]


def _ayarlari_oku():
    try:
        with open(AYAR_DOSYASI, encoding="utf-8") as dosya:
            ayarlar = json.load(dosya)
        return ayarlar if isinstance(ayarlar, dict) else {}
    except (OSError, ValueError):            # dosya yok ya da bozuk: varsayılanlar
        return {}


def kayitli_mod(varsayilan="dark"):
    """En son seçilen tema ('light' / 'dark')."""
    mod = _ayarlari_oku().get("tema")
    return mod if mod in MODLAR else varsayilan


def modu_kaydet(mod):
    """Tema seçimini ayarlar.json'a yazar; yazılamazsa uygulama yine çalışır."""
    if mod not in MODLAR:
        return
    ayarlar = _ayarlari_oku()
    ayarlar["tema"] = mod
    try:
        with open(AYAR_DOSYASI, "w", encoding="utf-8") as dosya:
            json.dump(ayarlar, dosya, ensure_ascii=False, indent=2)
    except OSError:
        pass


def uygula(mod="dark"):
    """customtkinter'ın varsayılan widget renklerini bu temaya göre ayarlar.
    Herhangi bir widget oluşturulmadan önce çağrılmalıdır."""
    ctk.set_appearance_mode(mod)
    ctk.set_default_color_theme("blue")
    t = ctk.ThemeManager.theme
    liste = list

    t["CTk"]["fg_color"] = liste(ZEMIN)
    t["CTkToplevel"]["fg_color"] = liste(ZEMIN)
    t["CTkFrame"].update(fg_color=liste(KART), top_fg_color=liste(KART),
                         border_color=liste(KENAR), corner_radius=KOSE_KART)
    t["CTkButton"].update(fg_color=liste(VURGU), hover_color=liste(VURGU_KOYU),
                          text_color=liste(VURGU_YAZI), border_color=liste(KENAR_GUCLU),
                          corner_radius=KOSE)
    t["CTkLabel"]["text_color"] = liste(YAZI)
    t["CTkEntry"].update(fg_color=liste(KART), border_color=liste(KENAR_GUCLU),
                         text_color=liste(YAZI), placeholder_text_color=liste(SILIK),
                         border_width=1, corner_radius=KOSE)
    t["CTkComboBox"].update(fg_color=liste(KART), border_color=liste(KENAR_GUCLU),
                            button_color=liste(KART), button_hover_color=liste(YUZEY),
                            text_color=liste(YAZI), border_width=1, corner_radius=KOSE)
    t["DropdownMenu"].update(fg_color=liste(KART), hover_color=liste(YUZEY),
                             text_color=liste(YAZI))
    t["CTkScrollbar"].update(fg_color="transparent", button_color=liste(KENAR_GUCLU),
                             button_hover_color=liste(SILIK), corner_radius=6)
    t["CTkScrollableFrame"]["label_fg_color"] = liste(KART)
    t["CTkSegmentedButton"].update(
        fg_color=liste(YUZEY), selected_color=liste(KART), selected_hover_color=liste(KART),
        unselected_color=liste(YUZEY), unselected_hover_color=liste(KENAR),
        text_color=liste(YAZI), corner_radius=KOSE)
    t["CTkSwitch"].update(progress_color=liste(VURGU))
