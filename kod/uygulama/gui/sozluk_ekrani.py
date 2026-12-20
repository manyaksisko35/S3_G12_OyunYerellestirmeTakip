"""Proje terim sözlüğü ekranı."""
from uygulama.gui.ortak import CrudEkrani, Girdi, KayitSecim, onizleme


class SozlukEkrani(CrudEkrani):
    BASLIK = "Terim Sözlüğü"
    ACIKLAMA = "Projelere özel terimler"
    AD = "terim"
    SUTUNLAR = [("Proje", 150), ("Kaynak Terim", 160), ("Hedef Terim", 160),
                ("Not", 260)]
    PROJE_FILTRESI = True

    def form_olustur(self, form):
        self.proje = KayitSecim(form, "Proje")
        self.alanlar = [
            self.proje,
            Girdi(form, "Kaynak Terim"),
            Girdi(form, "Hedef Terim"),
            Girdi(form, "Not"),
        ]

    def secenekleri_yukle(self):
        projeler = self.secenek_al("proje_secenekleri")
        self.proje.doldur(projeler)
        self.filtre_doldur(projeler)

    def tablo_degerleri(self, satir):
        _, _, proje, kaynak, hedef, aciklama = satir
        return (proje, kaynak, hedef, aciklama)

    def form_degerleri(self, satir):
        _, proje_id, _, kaynak, hedef, aciklama = satir
        return (proje_id, kaynak, hedef, aciklama)


if __name__ == "__main__":
    onizleme(SozlukEkrani, [
        (1, 1, "Gölge Diyarı", "Mana", "Mana", "Çevrilmeyecek"),
        (2, 1, "Gölge Diyarı", "Quest", "Görev", "Tüm arayüzde aynı kullanılacak"),
    ])
