-- =====================================================================
--  Örnek sorgular (raporlar)
-- =====================================================================

USE oyun_yerellestirme;

-- 1) Projeler: müşteri ve ilerleme yüzdesiyle (görünüm kullanır)
SELECT oyun_adi, firma_adi, CONCAT(kaynak_dil, ' → ', hedef_dil) AS dil_cifti,
       DATE_FORMAT(teslim_tarihi, '%d.%m.%Y') AS teslim, durum,
       CONCAT('%', ilerleme) AS ilerleme
FROM v_proje
ORDER BY teslim_tarihi;

-- 2) Teslim tarihi geçmiş ama tamamlanmamış görevler
SELECT g.baslik, p.oyun_adi, CONCAT(c.ad, ' ', c.soyad) AS cevirmen,
       g.teslim_tarihi, DATEDIFF(CURDATE(), g.teslim_tarihi) AS gecikme_gun, g.durum
FROM gorev g
JOIN proje p    ON p.proje_id = g.proje_id
JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id
WHERE g.durum <> 'Tamamlandı' AND g.teslim_tarihi < CURDATE()
ORDER BY gecikme_gun DESC;

-- 3) Önümüzdeki 14 gün içinde teslimi olan görevler
SELECT g.baslik, p.oyun_adi, CONCAT(c.ad, ' ', c.soyad) AS cevirmen,
       g.teslim_tarihi, g.durum
FROM gorev g
JOIN proje p    ON p.proje_id = g.proje_id
JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id
WHERE g.durum <> 'Tamamlandı'
  AND g.teslim_tarihi BETWEEN CURDATE() AND CURDATE() + INTERVAL 14 DAY
ORDER BY g.teslim_tarihi;

-- 4) Çevirmen iş yükü: bekleyen görev sayısı ve kelime toplamı
SELECT CONCAT(c.ad, ' ', c.soyad) AS cevirmen,
       CONCAT(c.kaynak_dil, ' → ', c.hedef_dil) AS dil_cifti,
       COUNT(g.gorev_id) AS bekleyen_gorev,
       COALESCE(SUM(g.kelime_sayisi), 0) AS bekleyen_kelime
FROM cevirmen c
LEFT JOIN gorev g ON g.cevirmen_id = c.cevirmen_id AND g.durum <> 'Tamamlandı'
GROUP BY c.cevirmen_id, c.ad, c.soyad, c.kaynak_dil, c.hedef_dil
ORDER BY bekleyen_kelime DESC;

-- 5) Çevirmen başına tamamlanan kelime (performans)
SELECT CONCAT(c.ad, ' ', c.soyad) AS cevirmen,
       COUNT(g.gorev_id) AS tamamlanan_gorev,
       SUM(g.kelime_sayisi) AS tamamlanan_kelime
FROM cevirmen c
JOIN gorev g ON g.cevirmen_id = c.cevirmen_id
WHERE g.durum = 'Tamamlandı'
GROUP BY c.cevirmen_id, c.ad, c.soyad
ORDER BY tamamlanan_kelime DESC;

-- 6) Müşteri başına proje sayısı ve toplam kelime
SELECT m.firma_adi,
       COUNT(p.proje_id) AS proje_sayisi,
       COALESCE(SUM(p.toplam_kelime), 0) AS toplam_kelime
FROM musteri m
LEFT JOIN proje p ON p.musteri_id = m.musteri_id
GROUP BY m.musteri_id, m.firma_adi
ORDER BY toplam_kelime DESC;

-- 7) Dil çiftine göre proje sayısı ve kelime (iptal edilenler hariç)
SELECT kaynak_dil, hedef_dil, COUNT(*) AS proje_sayisi, SUM(toplam_kelime) AS toplam_kelime
FROM proje
WHERE durum <> 'İptal'
GROUP BY kaynak_dil, hedef_dil
ORDER BY toplam_kelime DESC;

-- 8) Projelerde görevlere henüz dağıtılmamış kelime
SELECT p.oyun_adi, p.hedef_dil, p.toplam_kelime,
       COALESCE(SUM(g.kelime_sayisi), 0) AS dagitilan,
       p.toplam_kelime - COALESCE(SUM(g.kelime_sayisi), 0) AS dagitilmayan
FROM proje p
LEFT JOIN gorev g ON g.proje_id = p.proje_id
WHERE p.durum IN ('Beklemede', 'Devam Ediyor')
GROUP BY p.proje_id, p.oyun_adi, p.hedef_dil, p.toplam_kelime
HAVING dagitilmayan > 0;

-- 9) Hiç görev atanmamış çevirmenler
SELECT c.ad, c.soyad, c.kaynak_dil, c.hedef_dil
FROM cevirmen c
WHERE NOT EXISTS (SELECT 1 FROM gorev g WHERE g.cevirmen_id = c.cevirmen_id);

-- 10) Bir projenin terim sözlüğü (örnek: Gölge Diyarı)
SELECT t.kaynak_terim, t.hedef_terim, t.aciklama
FROM terim t
JOIN proje p ON p.proje_id = t.proje_id
WHERE p.oyun_adi = 'Gölge Diyarı'
ORDER BY t.kaynak_terim;

-- 11) Panel özeti tek sorguda
SELECT (SELECT COUNT(*) FROM proje)                                AS toplam_proje,
       (SELECT COUNT(*) FROM proje WHERE durum = 'Devam Ediyor')   AS devam_eden_proje,
       (SELECT COUNT(DISTINCT cevirmen_id) FROM gorev
         WHERE durum <> 'Tamamlandı')                              AS aktif_cevirmen,
       (SELECT COUNT(*) FROM gorev WHERE durum <> 'Tamamlandı')    AS bekleyen_gorev;
