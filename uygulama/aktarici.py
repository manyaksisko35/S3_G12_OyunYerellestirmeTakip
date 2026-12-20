"""Tablo verisini .csv dosyasına yazan CsvAktarici sınıfı."""
import csv
from datetime import date
from decimal import Decimal


class AktarimHatasi(Exception):
    """Dosya yazılamadığında atılır; mesajı kullanıcıya gösterilir."""


class CsvAktarici:
    # Excel'in Türkçe karakterleri ve sütunları doğru açması için
    KODLAMA = "utf-8-sig"
    AYRAC = ";"

    def __init__(self, basliklar):
        self.basliklar = list(basliklar)

    @staticmethod
    def _hucre(deger):
        if deger is None:
            return ""
        if isinstance(deger, date):
            return deger.strftime("%d.%m.%Y")
        if isinstance(deger, Decimal):
            if deger == deger.to_integral_value():
                return str(int(deger))
            return str(deger).replace(".", ",")
        return str(deger)

    def yaz(self, yol, satirlar):
        """Başlıkları ve satırları dosyaya yazar, yazılan satır sayısını döndürür."""
        adet = 0
        try:
            with open(yol, "w", newline="", encoding=self.KODLAMA) as dosya:
                yazici = csv.writer(dosya, delimiter=self.AYRAC)
                yazici.writerow(self.basliklar)
                for satir in satirlar:
                    yazici.writerow([self._hucre(deger) for deger in satir])
                    adet += 1
        except PermissionError:
            raise AktarimHatasi("Dosya yazılamadı. Dosya Excel'de açıksa kapatıp "
                                "tekrar deneyin.") from None
        except FileNotFoundError:
            raise AktarimHatasi("Dosya yazılamadı: seçilen klasör bulunamadı.") from None
        except OSError:
            raise AktarimHatasi("Dosya yazılamadı. Başka bir konum seçip "
                                "tekrar deneyin.") from None
        return adet
