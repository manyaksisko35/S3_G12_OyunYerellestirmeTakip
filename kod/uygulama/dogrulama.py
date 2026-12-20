"""Form alanlarının doğrulanması ve normalleştirilmesi.

Her fonksiyon arayüzden gelen ham değeri alır; geçerliyse temizlenmiş
değeri döndürür, değilse kullanıcıya gösterilecek mesajla ValueError atar.
"""
import re
from datetime import date
from decimal import Decimal

HARF = "A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîû"
_ISIM = re.compile(rf"[{HARF}]+(?:[ '\-][{HARF}]+)*")
_EPOSTA = re.compile(
    r"[A-Za-z0-9_%+\-]+(?:\.[A-Za-z0-9_%+\-]+)*"
    r"@[A-Za-z0-9](?:[A-Za-z0-9\-]*[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9\-]*[A-Za-z0-9])?)*\.[A-Za-z]{2,}")
_TAM_SAYI = re.compile(r"\d{1,3}(?:[. ]\d{3})+|\d+")   # 1500 / 1.500 / 1 500
_UCRET = re.compile(r"\d+(?:[.,]\d{1,2})?")              # 0,45 / 0.45 / 2
_TARIH = re.compile(r"(\d{1,2})[./\-](\d{1,2})[./\-](\d{4})")


def _ham(deger):
    return "" if deger is None else str(deger).strip()


def zorunlu(deger, alan):
    ham = _ham(deger)
    if not ham:
        raise ValueError(f"'{alan}' alanı boş bırakılamaz.")
    return ham


def metin_alani(deger, alan, en_az=1, en_cok=100, zorunlu_mu=True):
    ham = zorunlu(deger, alan) if zorunlu_mu else _ham(deger)
    ham = re.sub(r"\s+", " ", ham)
    if ham and len(ham) < en_az:
        raise ValueError(f"'{alan}' en az {en_az} karakter olmalıdır.")
    if len(ham) > en_cok:
        raise ValueError(f"'{alan}' en fazla {en_cok} karakter olabilir.")
    return ham


def isim(deger, alan):
    ham = metin_alani(deger, alan, en_az=2, en_cok=50)
    if not _ISIM.fullmatch(ham):
        raise ValueError(f"'{alan}' yalnızca harf içerebilir "
                         "(boşluk, kesme işareti ve tire kullanılabilir).")
    return ham


def eposta(deger, alan="E-posta"):
    ham = zorunlu(deger, alan)
    if len(ham) > 100 or not _EPOSTA.fullmatch(ham):
        raise ValueError(f"'{alan}' geçerli bir e-posta adresi değil "
                         "(ör. ad@firma.com).")
    return ham.lower()


def telefon(deger, alan="Telefon"):
    """Türkiye numarası; '0532 123 45 67' biçimine çevrilir."""
    ham = zorunlu(deger, alan)
    if not re.fullmatch(r"[\d\s()+\-]+", ham):
        raise ValueError(f"'{alan}' yalnızca rakam, boşluk, +, - ve parantez içerebilir.")
    rakam = re.sub(r"\D", "", ham)
    if len(rakam) == 12 and rakam.startswith("90"):        # +90 532 ...
        rakam = "0" + rakam[2:]
    elif len(rakam) == 10 and not rakam.startswith("0"):  # 532 ...
        rakam = "0" + rakam
    if len(rakam) != 11 or not rakam.startswith("0") or rakam[1] == "0":
        raise ValueError(f"'{alan}' geçerli bir telefon numarası değil "
                         "(ör. 0532 123 45 67).")
    return f"{rakam[:4]} {rakam[4:7]} {rakam[7:9]} {rakam[9:]}"


def tam_sayi(deger, alan, en_az=0, en_cok=None):
    ham = zorunlu(deger, alan)
    if not _TAM_SAYI.fullmatch(ham):
        raise ValueError(f"'{alan}' tam sayı olmalıdır.")
    sayi = int(re.sub(r"[. ]", "", ham))
    if sayi < en_az:
        raise ValueError(f"'{alan}' en az {en_az} olmalıdır.")
    if en_cok is not None and sayi > en_cok:
        raise ValueError(f"'{alan}' en fazla {en_cok:,} olabilir.".replace(",", "."))
    return sayi


def ucret(deger, alan, en_cok=1000):
    """Kuruşlu para değeri; virgül veya nokta kullanılabilir -> Decimal"""
    ham = zorunlu(deger, alan).replace(" ", "")
    if not _UCRET.fullmatch(ham):
        raise ValueError(f"'{alan}' sayı olmalıdır, en fazla 2 kuruş hanesi "
                         "olabilir (ör. 0,45).")
    tutar = Decimal(ham.replace(",", "."))
    if tutar > en_cok:
        raise ValueError(f"'{alan}' en fazla {en_cok} olabilir.")
    return tutar


def para_metni(tutar):
    """1234.5 -> '1.234,50 ₺'"""
    if tutar is None:
        return ""
    return f"{tutar:,.2f} ₺".replace(",", "#").replace(".", ",").replace("#", ".")


def tarih(deger, alan):
    """GG.AA.YYYY (ayraç olarak / veya - de kabul edilir) -> date"""
    if isinstance(deger, date):
        return deger
    ham = zorunlu(deger, alan)
    eslesme = _TARIH.fullmatch(ham)
    if not eslesme:
        raise ValueError(f"'{alan}' GG.AA.YYYY biçiminde olmalıdır (ör. 15.01.2027).")
    gun, ay, yil = (int(p) for p in eslesme.groups())
    try:
        sonuc = date(yil, ay, gun)
    except ValueError:
        raise ValueError(f"'{alan}' takvimde olmayan bir tarih: {ham}") from None
    if not 2000 <= sonuc.year <= 2100:
        raise ValueError(f"'{alan}' 2000 ile 2100 yılları arasında olmalıdır.")
    return sonuc


def secim(deger, alan, secenekler):
    ham = _ham(deger)
    if not ham:
        raise ValueError(f"'{alan}' için bir seçim yapın.")
    if ham not in secenekler:
        raise ValueError(f"'{alan}' için geçersiz seçim: {ham}")
    return ham


def dil_cifti(kaynak, hedef, diller):
    kaynak = secim(kaynak, "Kaynak Dil", diller)
    hedef = secim(hedef, "Hedef Dil", diller)
    if kaynak == hedef:
        raise ValueError("Kaynak dil ile hedef dil aynı olamaz.")
    return kaynak, hedef


def kayit_secimi(kayit_id, alan):
    if kayit_id is None or kayit_id == "":
        raise ValueError(f"'{alan}' seçilmelidir.")
    return kayit_id


def tarih_metni(gun):
    return gun.strftime("%d.%m.%Y")
