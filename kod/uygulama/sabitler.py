"""Arayüz ve servis katmanının ortak kullandığı sabit listeler."""

DILLER = ["Türkçe", "İngilizce", "Almanca", "Fransızca",
          "İspanyolca", "Japonca", "Rusça", "Portekizce"]

PROJE_DURUMLARI = ["Beklemede", "Devam Ediyor", "Tamamlandı", "İptal"]

GOREV_DURUMLARI = ["Atandı", "Çeviride", "Kontrolde", "Tamamlandı"]

TAMAMLANDI = "Tamamlandı"
IPTAL = "İptal"
DEVAM_EDIYOR = "Devam Ediyor"
BEKLEMEDE = "Beklemede"

EN_FAZLA_ACIK_GOREV = 5      # bir çevirmene aynı anda verilebilecek açık görev
