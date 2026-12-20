-- =====================================================================
--  Oyun Yerelleştirme Proje Takip Sistemi - Veritabanı Şeması
--  MySQL 8.0.16+ / MariaDB 10.2+ (XAMPP)
--
--  DİKKAT: Tablolar silinip yeniden oluşturulur, mevcut veriler gider.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS oyun_yerellestirme
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE oyun_yerellestirme;

DROP VIEW IF EXISTS v_proje;
DROP TABLE IF EXISTS terim;
DROP TABLE IF EXISTS gorev;
DROP TABLE IF EXISTS proje;
DROP TABLE IF EXISTS cevirmen;
DROP TABLE IF EXISTS musteri;

-- Oyun stüdyoları
CREATE TABLE musteri (
    musteri_id     INT AUTO_INCREMENT PRIMARY KEY,
    firma_adi      VARCHAR(100) NOT NULL,
    yetkili_ad     VARCHAR(50)  NOT NULL,
    yetkili_soyad  VARCHAR(50)  NOT NULL,
    eposta         VARCHAR(100) NOT NULL,
    telefon        VARCHAR(20)  NOT NULL,
    CONSTRAINT uq_musteri_firma  UNIQUE (firma_adi),
    CONSTRAINT uq_musteri_eposta UNIQUE (eposta)
) ENGINE = InnoDB;

-- Çevirmenler (her çevirmenin bir dil çifti var)
CREATE TABLE cevirmen (
    cevirmen_id    INT AUTO_INCREMENT PRIMARY KEY,
    ad             VARCHAR(50)  NOT NULL,
    soyad          VARCHAR(50)  NOT NULL,
    eposta         VARCHAR(100) NOT NULL,
    telefon        VARCHAR(20)  NOT NULL,
    kaynak_dil     VARCHAR(30)  NOT NULL,
    hedef_dil      VARCHAR(30)  NOT NULL,
    deneyim_yili   TINYINT UNSIGNED NOT NULL DEFAULT 0,
    kelime_ucreti  DECIMAL(6, 2) NOT NULL DEFAULT 0,
    CONSTRAINT uq_cevirmen_eposta UNIQUE (eposta),
    CONSTRAINT ck_cevirmen_dil     CHECK (kaynak_dil <> hedef_dil),
    CONSTRAINT ck_cevirmen_deneyim CHECK (deneyim_yili <= 60),
    CONSTRAINT ck_cevirmen_ucret   CHECK (kelime_ucreti >= 0)
) ENGINE = InnoDB;

-- Yerelleştirme projeleri
CREATE TABLE proje (
    proje_id          INT AUTO_INCREMENT PRIMARY KEY,
    oyun_adi          VARCHAR(100) NOT NULL,
    musteri_id        INT          NOT NULL,
    kaynak_dil        VARCHAR(30)  NOT NULL,
    hedef_dil         VARCHAR(30)  NOT NULL,
    baslangic_tarihi  DATE         NOT NULL,
    teslim_tarihi     DATE         NOT NULL,
    toplam_kelime     INT UNSIGNED NOT NULL,
    durum             ENUM('Beklemede', 'Devam Ediyor', 'Tamamlandı', 'İptal')
                      NOT NULL DEFAULT 'Beklemede',
    CONSTRAINT fk_proje_musteri FOREIGN KEY (musteri_id)
        REFERENCES musteri (musteri_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT uq_proje UNIQUE (musteri_id, oyun_adi, kaynak_dil, hedef_dil),
    CONSTRAINT ck_proje_dil    CHECK (kaynak_dil <> hedef_dil),
    CONSTRAINT ck_proje_tarih  CHECK (teslim_tarihi >= baslangic_tarihi),
    CONSTRAINT ck_proje_kelime CHECK (toplam_kelime > 0)
) ENGINE = InnoDB;

-- Projelerin çevirmenlere dağıtılan parçaları
CREATE TABLE gorev (
    gorev_id       INT AUTO_INCREMENT PRIMARY KEY,
    proje_id       INT          NOT NULL,
    cevirmen_id    INT          NOT NULL,
    baslik         VARCHAR(150) NOT NULL,
    kelime_sayisi  INT UNSIGNED NOT NULL,
    teslim_tarihi  DATE         NOT NULL,
    durum          ENUM('Atandı', 'Çeviride', 'Kontrolde', 'Tamamlandı')
                   NOT NULL DEFAULT 'Atandı',
    CONSTRAINT fk_gorev_proje FOREIGN KEY (proje_id)
        REFERENCES proje (proje_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_gorev_cevirmen FOREIGN KEY (cevirmen_id)
        REFERENCES cevirmen (cevirmen_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT uq_gorev_baslik UNIQUE (proje_id, baslik),
    CONSTRAINT ck_gorev_kelime CHECK (kelime_sayisi > 0),
    INDEX ix_gorev_teslim (teslim_tarihi, durum)
) ENGINE = InnoDB;

-- Projeye özel terim sözlüğü
CREATE TABLE terim (
    terim_id      INT AUTO_INCREMENT PRIMARY KEY,
    proje_id      INT          NOT NULL,
    kaynak_terim  VARCHAR(100) NOT NULL,
    hedef_terim   VARCHAR(100) NOT NULL,
    aciklama      VARCHAR(300) NULL,
    CONSTRAINT fk_terim_proje FOREIGN KEY (proje_id)
        REFERENCES proje (proje_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT uq_terim UNIQUE (proje_id, kaynak_terim)
) ENGINE = InnoDB;

-- Proje listesi: müşteri adı ve ilerleme yüzdesiyle
-- İlerleme = tamamlanan görevlerin kelime sayısı / projenin toplam kelimesi
-- Maliyet = görevlerin kelime sayısı x görevdeki çevirmenin kelime ücreti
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
