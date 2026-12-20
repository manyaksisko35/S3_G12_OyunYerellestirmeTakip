-- =====================================================================
--  Var olan veritabanına çevirmen kelime ücreti ekler (veriler silinmez).
--  sema.sql ile yeni kurulum yapılıyorsa buna gerek yok.
-- =====================================================================

USE oyun_yerellestirme;

ALTER TABLE cevirmen
    ADD COLUMN kelime_ucreti DECIMAL(6, 2) NOT NULL DEFAULT 0 AFTER deneyim_yili,
    ADD CONSTRAINT ck_cevirmen_ucret CHECK (kelime_ucreti >= 0);

-- Mevcut çevirmenlerin ücretleri (TL). Listede olmayanlar 0 kalır,
-- uygulamadan düzenlenebilir.
UPDATE cevirmen SET kelime_ucreti = 0.40 WHERE eposta = 'elif.aydin@ceviri.net';
UPDATE cevirmen SET kelime_ucreti = 0.55 WHERE eposta = 'burak.sahin@ceviri.net';
UPDATE cevirmen SET kelime_ucreti = 0.30 WHERE eposta = 'zeynep.koc@ceviri.net';
UPDATE cevirmen SET kelime_ucreti = 0.75 WHERE eposta = 'can.yildiz@ceviri.net';
UPDATE cevirmen SET kelime_ucreti = 0.50 WHERE eposta = 'deniz.arslan@ceviri.net';
UPDATE cevirmen SET kelime_ucreti = 0.60 WHERE eposta = 'mert.celik@ceviri.net';
UPDATE cevirmen SET kelime_ucreti = 0.45 WHERE eposta = 'selin.ozturk@ceviri.net';
UPDATE cevirmen SET kelime_ucreti = 0.50 WHERE eposta = 'ece.polat@ceviri.net';

DROP VIEW IF EXISTS v_proje;
CREATE VIEW v_proje AS
SELECT p.proje_id,
       p.oyun_adi,
       p.musteri_id,
       m.firma_adi,
       p.kaynak_dil,
       p.hedef_dil,
       p.baslangic_tarihi,
       p.teslim_tarihi,
       p.toplam_kelime,
       p.durum,
       CAST(LEAST(100, FLOOR(
           COALESCE(SUM(CASE WHEN g.durum = 'Tamamlandı' THEN g.kelime_sayisi END), 0)
           * 100 / p.toplam_kelime)) AS UNSIGNED) AS ilerleme,
       COALESCE(SUM(g.kelime_sayisi * c.kelime_ucreti), 0) AS maliyet
FROM proje p
JOIN musteri m ON m.musteri_id = p.musteri_id
LEFT JOIN gorev g ON g.proje_id = p.proje_id
LEFT JOIN cevirmen c ON c.cevirmen_id = g.cevirmen_id
GROUP BY p.proje_id, p.oyun_adi, p.musteri_id, m.firma_adi, p.kaynak_dil,
         p.hedef_dil, p.baslangic_tarihi, p.teslim_tarihi, p.toplam_kelime, p.durum;
