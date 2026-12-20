-- =====================================================================
--  Örnek veriler
--  Önce sema.sql çalıştırılmalıdır.
--
--  DİKKAT: Tablolardaki mevcut kayıtlar silinir.
--  Tarihler bugüne göre hesaplanır (CURDATE()); böylece panelde her
--  zaman gecikmiş ve teslimi yaklaşan görevler görünür.
-- =====================================================================

USE oyun_yerellestirme;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE terim;
TRUNCATE TABLE gorev;
TRUNCATE TABLE proje;
TRUNCATE TABLE cevirmen;
TRUNCATE TABLE musteri;
SET FOREIGN_KEY_CHECKS = 1;

INSERT INTO musteri (musteri_id, firma_adi, yetkili_ad, yetkili_soyad, eposta, telefon) VALUES
    (1, 'Pixel Forge',         'Ayşe',  'Demir',  'ayse.demir@pixelforge.com', '0532 410 22 01'),
    (2, 'Nova Games',          'Mert',  'Kaya',   'mert@novagames.com',        '0533 520 18 44'),
    (3, 'Kızıl Ejder Stüdyo',  'Hakan', 'Yılmaz', 'hakan@kizilejder.com.tr',   '0216 555 40 10'),
    (4, 'Moonlit Interactive', 'Sena',  'Kurt',   'sena.kurt@moonlit.io',      '0542 300 77 12'),
    (5, 'Atlas Oyun Yazılım',  'Emre',  'Aksoy',  'emre.aksoy@atlasoyun.com',  '0212 444 19 23');

INSERT INTO cevirmen (cevirmen_id, ad, soyad, eposta, telefon, kaynak_dil, hedef_dil, deneyim_yili) VALUES
    (1, 'Elif',   'Aydın',  'elif.aydin@ceviri.net',   '0533 101 20 30', 'İngilizce', 'Türkçe',    5),
    (2, 'Burak',  'Şahin',  'burak.sahin@ceviri.net',  '0535 202 31 41', 'İngilizce', 'Türkçe',    8),
    (3, 'Zeynep', 'Koç',    'zeynep.koc@ceviri.net',   '0536 303 42 52', 'İngilizce', 'Türkçe',    2),
    (4, 'Can',    'Yıldız', 'can.yildiz@ceviri.net',   '0537 404 53 63', 'Japonca',   'Türkçe',    3),
    (5, 'Deniz',  'Arslan', 'deniz.arslan@ceviri.net', '0538 505 64 74', 'Türkçe',    'İngilizce', 6),
    (6, 'Mert',   'Çelik',  'mert.celik@ceviri.net',   '0539 606 75 85', 'Türkçe',    'Almanca',   7),
    (7, 'Selin',  'Öztürk', 'selin.ozturk@ceviri.net', '0541 707 86 96', 'Türkçe',    'Almanca',   4),
    (8, 'Ece',    'Polat',  'ece.polat@ceviri.net',    '0543 808 97 07', 'Türkçe',    'Fransızca', 3);

-- Çevirmenlerin kelime başı ücretleri (TL)
UPDATE cevirmen SET kelime_ucreti = 0.40 WHERE cevirmen_id = 1;
UPDATE cevirmen SET kelime_ucreti = 0.55 WHERE cevirmen_id = 2;
UPDATE cevirmen SET kelime_ucreti = 0.30 WHERE cevirmen_id = 3;
UPDATE cevirmen SET kelime_ucreti = 0.75 WHERE cevirmen_id = 4;
UPDATE cevirmen SET kelime_ucreti = 0.50 WHERE cevirmen_id = 5;
UPDATE cevirmen SET kelime_ucreti = 0.60 WHERE cevirmen_id = 6;
UPDATE cevirmen SET kelime_ucreti = 0.45 WHERE cevirmen_id = 7;
UPDATE cevirmen SET kelime_ucreti = 0.50 WHERE cevirmen_id = 8;

INSERT INTO proje (proje_id, oyun_adi, musteri_id, kaynak_dil, hedef_dil,
                   baslangic_tarihi, teslim_tarihi, toplam_kelime, durum) VALUES
    (1, 'Gölge Diyarı',       1, 'İngilizce', 'Türkçe',    CURDATE() - INTERVAL 30 DAY, CURDATE() + INTERVAL 40 DAY, 60000, 'Devam Ediyor'),
    (2, 'Star Runner',        2, 'İngilizce', 'Türkçe',    CURDATE() - INTERVAL 10 DAY, CURDATE() + INTERVAL 60 DAY, 18000, 'Devam Ediyor'),
    (3, 'Sakura Kılıcı',      4, 'Japonca',   'Türkçe',    CURDATE() - INTERVAL 20 DAY, CURDATE() + INTERVAL 25 DAY, 25000, 'Devam Ediyor'),
    (4, 'Anadolu Efsaneleri', 5, 'Türkçe',    'İngilizce', CURDATE() - INTERVAL 60 DAY, CURDATE() - INTERVAL 5 DAY,  30000, 'Tamamlandı'),
    (5, 'Anadolu Efsaneleri', 5, 'Türkçe',    'Almanca',   CURDATE() + INTERVAL 5 DAY,  CURDATE() + INTERVAL 90 DAY, 30000, 'Beklemede'),
    (6, 'Kızıl Kale',         3, 'Türkçe',    'Fransızca', CURDATE() - INTERVAL 15 DAY, CURDATE() + INTERVAL 45 DAY, 20000, 'Devam Ediyor'),
    (7, 'Neon Sokaklar',      2, 'İngilizce', 'Türkçe',    CURDATE() + INTERVAL 10 DAY, CURDATE() + INTERVAL 80 DAY, 40000, 'İptal');

INSERT INTO gorev (proje_id, cevirmen_id, baslik, kelime_sayisi, teslim_tarihi, durum) VALUES
    -- Gölge Diyarı (60.000 kelime)
    (1, 1, 'Ana Hikâye Diyalogları - Bölüm 1', 15000, CURDATE() - INTERVAL 10 DAY, 'Tamamlandı'),
    (1, 2, 'Ana Hikâye Diyalogları - Bölüm 2', 15000, CURDATE() + INTERVAL 5 DAY,  'Çeviride'),
    (1, 3, 'Arayüz ve Menü Metinleri',          4000, CURDATE() - INTERVAL 2 DAY,  'Kontrolde'),
    (1, 2, 'Eşya ve Yetenek Açıklamaları',      6000, CURDATE() + INTERVAL 12 DAY, 'Çeviride'),
    (1, 1, 'Yan Görevler',                     12000, CURDATE() + INTERVAL 25 DAY, 'Atandı'),
    -- Star Runner (18.000 kelime)
    (2, 2, 'Mağaza Sayfası ve Başarımlar',      1500, CURDATE() - INTERVAL 1 DAY,  'Tamamlandı'),
    (2, 3, 'Öğretici (Tutorial) Metinleri',     3000, CURDATE() + INTERVAL 3 DAY,  'Çeviride'),
    (2, 1, 'Görev Günlüğü',                     5000, CURDATE() + INTERVAL 20 DAY, 'Atandı'),
    -- Sakura Kılıcı (25.000 kelime)
    (3, 4, 'Diyaloglar - Perde 1',              9000, CURDATE() - INTERVAL 5 DAY,  'Tamamlandı'),
    (3, 4, 'Diyaloglar - Perde 2',              9000, CURDATE() + INTERVAL 8 DAY,  'Çeviride'),
    (3, 4, 'Ara Sahne Altyazıları',             4000, CURDATE() + INTERVAL 20 DAY, 'Atandı'),
    -- Anadolu Efsaneleri / İngilizce (30.000 kelime, tamamlandı)
    (4, 5, 'Hikâye Metinleri',                 23000, CURDATE() - INTERVAL 30 DAY, 'Tamamlandı'),
    (4, 5, 'Arayüz Metinleri',                  5000, CURDATE() - INTERVAL 20 DAY, 'Tamamlandı'),
    (4, 5, 'Mağaza ve Pazarlama Metinleri',     2000, CURDATE() - INTERVAL 10 DAY, 'Tamamlandı'),
    -- Anadolu Efsaneleri / Almanca (30.000 kelime, beklemede)
    (5, 6, 'Hikâye Metinleri',                 18000, CURDATE() + INTERVAL 60 DAY, 'Atandı'),
    (5, 7, 'Arayüz Metinleri',                  5000, CURDATE() + INTERVAL 30 DAY, 'Atandı'),
    -- Kızıl Kale (20.000 kelime)
    (6, 8, 'Diyaloglar',                       12000, CURDATE() + INTERVAL 10 DAY, 'Çeviride'),
    (6, 8, 'Menü ve Ayarlar',                   2500, CURDATE() - INTERVAL 3 DAY,  'Kontrolde');

INSERT INTO terim (proje_id, kaynak_terim, hedef_terim, aciklama) VALUES
    (1, 'Shadowlands',   'Gölge Diyarı',  'Oyunun adı, her yerde aynı yazılacak.'),
    (1, 'Quest',         'Görev',         'Tüm arayüzde aynı kullanılacak.'),
    (1, 'Mana',          'Mana',          'Çevrilmeyecek.'),
    (1, 'Health Potion', 'Can İksiri',    NULL),
    (1, 'Skill Tree',    'Yetenek Ağacı', NULL),
    (1, 'Save Point',    'Kayıt Noktası', NULL),
    (2, 'Hyperdrive',    'Hiper Sürüş',   NULL),
    (2, 'Mothership',    'Ana Gemi',      NULL),
    (2, 'Fuel Cell',     'Yakıt Hücresi', NULL),
    (3, '侍 (Samurai)',  'Samuray',       'TDK yazımı kullanılacak.'),
    (3, '刀 (Katana)',   'Katana',        'Çevrilmeyecek.'),
    (3, '先生 (Sensei)', 'Usta',          'Hitap olarak kullanıldığında "Usta" yazılacak.'),
    (4, 'Şahmeran',      'Shahmaran',     'Mitolojik ad, ilk geçtiği yerde kısa açıklama eklenecek.'),
    (4, 'Tepegöz',       'Tepegöz',       'Çevrilmeyecek, Dede Korkut karakteri.'),
    (5, 'Şahmeran',      'Schahmaran',    NULL),
    (6, 'Kale',          'Forteresse',    NULL),
    (6, 'Şövalye',       'Chevalier',     NULL);
