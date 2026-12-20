"""Görev listesinden genel özet çıkaran Rapor sınıfı.

Veritabanına bağlı değildir; servis görevleri tek tek ekler, sınıf da
toplam kelimeyi, tamamlanma oranını ve geciken görev sayısını hesaplar.
"""
from datetime import date

from uygulama.sabitler import TAMAMLANDI


class Rapor:
    def __init__(self, bugun=None):
        self.bugun = bugun or date.today()
        self.gorev_sayisi = 0
        self.toplam_kelime = 0
        self.tamamlanan_kelime = 0
        self.geciken_gorev = 0

    def gorev_ekle(self, kelime, teslim, durum):
        self.gorev_sayisi += 1
        self.toplam_kelime += kelime
        if durum == TAMAMLANDI:
            self.tamamlanan_kelime += kelime
        elif teslim < self.bugun:
            self.geciken_gorev += 1

    @property
    def tamamlanma_orani(self):
        """Tamamlanan kelimenin toplam kelimeye oranı (yüzde, tam sayı)."""
        if not self.toplam_kelime:
            return 0
        return self.tamamlanan_kelime * 100 // self.toplam_kelime

    def ozet(self):
        """Ekranda gösterilecek tek satırlık özet."""
        kelime = f"{self.toplam_kelime:,}".replace(",", ".")
        return (f"{self.gorev_sayisi} görev, {kelime} kelime · "
                f"%{self.tamamlanma_orani} tamamlandı · "
                f"{self.geciken_gorev} geciken görev")
