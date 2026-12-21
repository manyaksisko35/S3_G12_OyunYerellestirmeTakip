# Oyun Yerelleştirme Proje Takip Sistemi

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/Aray%C3%BCz-CustomTkinter-4F46E5)
![MySQL](https://img.shields.io/badge/Veritaban%C4%B1-MySQL%20%2F%20MariaDB-4479A1?logo=mysql&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D4?logo=windows&logoColor=white)

Oyun stüdyolarından gelen yerelleştirme (çeviri) projelerini takip eden bir masaüstü uygulaması.
Müşteriler, çevirmenler, projeler, çevirmenlere dağıtılan görevler ve projeye özel terim
sözlükleri tek yerden yönetilir.

Python, [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) ve MySQL ile yazılmıştır.

![Genel bakış paneli (koyu tema)](docs/gorseller/dark-panel.png)

## Ekran görüntüleri

| Koyu tema | Açık tema |
| --- | --- |
| ![Görevler, koyu tema](docs/gorseller/dark-gorevler.png) | ![Görevler, açık tema](docs/gorseller/light-gorevler.png) |
| ![Projeler, koyu tema](docs/gorseller/dark-projeler.png) | ![Panel, açık tema](docs/gorseller/light-panel.png) |
| | ![Terim sözlüğü, açık tema](docs/gorseller/light-sozluk.png) |

## Özellikler

- **Panel:** Toplam / devam eden proje, aktif çevirmen ve bekleyen görev sayıları; gecikmiş ve
  14 gün içinde teslimi olan görevler
- **Projeler:** Müşteri, dil çifti, tarihler, kelime sayısı, durum ve otomatik hesaplanan ilerleme yüzdesi; çift tıklanınca projenin görevleri, terimleri ve
  ilerlemesi ayrı bir detay penceresinde açılır
- **Görevler:** Projeyi çevirmenlere parça parça dağıtma, durum takibi (Atandı → Çeviride → Kontrolde → Tamamlandı)
- **Çevirmenler ve Müşteriler:** İletişim bilgileri, dil çifti, deneyim
- **Terim Sözlüğü:** Her proje için kaynak ve hedef terimler, notlar
- **Raporlar:** Gecikmiş görevler, çevirmen iş yükü ve performansı, müşteri ve dil çifti
  özetleri, görevlere dağıtılmamış kelime, açık görevi olmayan çevirmenler
- Her ekranda arama, görev ve terimlerde proje filtresi
- Açık / koyu tema; son seçilen tema `ayarlar.json` dosyasında saklanır ve uygulama bir
  sonraki açılışta aynı temayla başlar
- Kayıt eklenince, güncellenince veya silinince köşede kısa bildirim; doğrulama hataları formun
  içinde gösterilir, silmeden önce onay sorulur

### Doğrulamalar ve kurallar

- Zorunlu alanlar; e-posta, telefon (`0532 123 45 67` biçimine çevrilir), tarih (`GG.AA.YYYY`) ve sayı kontrolleri
- Aynı firma, e-posta, proje, görev başlığı veya terim iki kez eklenemez
- Göreve atanan çevirmenin dil çifti projeyle aynı olmalı, görevin teslim tarihi proje tarihleri
  arasında kalmalı, görevlerin kelime toplamı projeyi aşmamalı
- Bitmemiş görevi olan proje "Tamamlandı" yapılamaz
- Bağlı kaydı olan müşteri, çevirmen veya proje silinemez

Kurallar uygulamada kontrol edilir, veritabanındaki `UNIQUE`, `FOREIGN KEY` ve `CHECK`
kısıtları da ikinci bir güvence sağlar.

## Klasör yapısı

```
├── README.md
├── docs/gorseller/           README ekran görüntüleri
└── kod/
    ├── main.py               Uygulamayı başlatır
    ├── kurulum.py            Veritabanını kurar (şema + örnek veriler)
    ├── requirements.txt
    ├── db_ayar.ornek.ini     Veritabanı bağlantı ayarları örneği
    ├── ayarlar.json          Tema tercihi (ilk tema değişiminde oluşur, git'e eklenmez)
    ├── sql/
    │   ├── sema.sql          Tablolar, ilişkiler, kısıtlar ve v_proje görünümü
    │   ├── ornek_veri.sql    Örnek kayıtlar
    │   ├── ornek_sorgular.sql  Rapor sorguları
    │   └── cevirmen_ucret.sql  Var olan veritabanına kelime ücreti sütununu ekler
    └── uygulama/
        ├── sabitler.py       Dil ve durum listeleri
        ├── modeller.py       Model sınıfları (Kayit, Kisi, Cevirmen, Yetkili, Musteri, Proje, Gorev, Terim)
        ├── dogrulama.py      Alan kontrol fonksiyonları (e-posta, telefon, tarih...)
        ├── veritabani.py     VeriTabani sınıfı: MySQL bağlantısı ve bütün SQL sorguları
        ├── servis.py         Servis sınıfı: iş kuralları (SQL içermez)
        ├── rapor.py          Rapor sınıfı: genel özet (kelime, tamamlanma, gecikme)
        ├── aktarici.py       CsvAktarici sınıfı: raporu CSV dosyasına yazar
        └── gui/              Arayüz ekranları (tema.py: renkler, yazı tipleri, ikonlar)
```

## Sınıf yapısı

Uygulama üç katmandan oluşur. Arayüz yalnızca `Servis` sınıfını çağırır, `Servis` iş
kurallarını kontrol edip `VeriTabani` sınıfını çağırır. SQL yalnızca `VeriTabani` içindedir
ve bütün sorgular parametrelidir.

```
Arayüz (uygulama/gui)  →  Servis (servis.py)  →  VeriTabani (veritabani.py)  →  MySQL
                               │
                               └── model sınıfları (modeller.py)
```

Model sınıfları (`modeller.py`):

```
Kayit                ortak ebeveyn: id (@property, salt okunur), dogrula(), degerler()
├── Kisi             ad, soyad, e-posta, telefon; tam_ad (@property)
│   ├── Cevirmen     + kaynak/hedef dil, deneyim; dil_cifti (@property)
│   └── Yetkili      müşteri firmanın iletişim kişisi
├── Musteri          firma adı + bir Yetkili nesnesi
├── Proje            dil_cifti, tamamlandi_mi (@property)
├── Gorev            tamamlandi_mi (@property)
└── Terim
```

- Her sınıf kendi alanlarını `_kontrol_et()` metodunda kontrol eder. Alt sınıflar önce
  `super()._kontrol_et()` ile ebeveynin alanlarını kontrol ettirir, sonra kendi alanlarını
  ekler (ör. `Cevirmen` → `Kisi`).
- `dogrula()` hata yoksa `None`, varsa kullanıcıya gösterilecek mesajı döndürür; `Servis`
  bu mesajla işlemi durdurur.
- `degerler()` kaydın veritabanına yazılacak değerlerini verir; `VeriTabani.kaydet()` yeni
  kayıtta `INSERT`, var olan kayıtta `UPDATE` çalıştırır.
- Birden fazla kaydı ilgilendiren kurallar (tekrar eden kayıt, dil çifti uyumu, kelime
  toplamı, proje tarihleri) `Servis` sınıfındadır.

## Kurulum

**Gereksinimler:** Python 3.10+, MySQL 8 veya MariaDB 10.2+ (ör. XAMPP)

Bütün komutlar `kod/` klasöründe çalıştırılır.

1. Bağımlılıkları kurun:

   ```bash
   cd kod
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   pip install -r requirements.txt
   ```

2. MySQL'i başlatın (XAMPP Control Panel → MySQL → Start).

3. Bağlantı ayarları XAMPP'in varsayılanlarından farklıysa (`root`, şifresiz, `localhost:3306`)
   `db_ayar.ornek.ini` dosyasını `db_ayar.ini` adıyla kopyalayıp düzenleyin.

4. Veritabanını kurun:

   ```bash
   python kurulum.py          # şema + örnek veriler
   python kurulum.py --bos    # yalnızca şema
   ```

   Aynı işlem phpMyAdmin'den `kod/sql/sema.sql` ve `kod/sql/ornek_veri.sql` içe aktarılarak da yapılabilir.

   > Kurulum tabloları silip yeniden oluşturur, mevcut veriler gider.

5. Uygulamayı çalıştırın:

   ```bash
   python main.py
   ```

## Veritabanı

| Tablo      | İçerik                                           |
|------------|--------------------------------------------------|
| `musteri`  | Oyun stüdyoları                                  |
| `cevirmen` | Çevirmenler ve dil çiftleri                      |
| `proje`    | Yerelleştirme projeleri (→ `musteri`)            |
| `gorev`    | Projelerin çevirmenlere dağıtılan parçaları (→ `proje`, `cevirmen`) |
| `terim`    | Projeye özel terim sözlüğü (→ `proje`)           |

`v_proje` görünümü projeleri müşteri adı ve ilerleme yüzdesiyle listeler. İlerleme, tamamlanan
görevlerin kelime sayısının projenin toplam kelimesine oranıdır.

`kod/sql/ornek_sorgular.sql` içinde gecikmiş görevler, çevirmen iş yükü, müşteri başına proje,
dil çiftine göre kelime gibi rapor sorguları bulunur.

## Geliştirme

Bir ekranı veritabanı olmadan, örnek verilerle tek başına açmak için (`kod/` klasöründen):

```bash
python -m uygulama.gui.proje_ekrani
```

## Ekip ve görev dağılımı

MBP 207 Görsel Programlama · Section 3, Grup 12 · [GitHub deposu](https://github.com/manyaksisko35/S3_G12_OyunYerellestirmeTakip)

| Grup üyesi | GitHub | Sorumlu olduğu bölüm |
| --- | --- | --- |
| Toprak Öz | [torpack](https://github.com/torpack) | MySQL bağlantısı ve yeniden bağlanma, kurulum betiği, beş tablo ve dört yabancı anahtar, `v_proje` ilerleme hesabı, örnek veriler ve 11 örnek SQL sorgusu. `VeriTabani` sınıfında parametreli sorgular, ortak kayıt işlemleri ve hata yönetimi. Sekiz model, `Servis` ve doğrulama kuralları. Arayüz tasarımı, tema kaydı, arama gecikmesi, ekran önbelleği, dosya düzeni ve README. |
| Hasan Alp Güngör | [manyaksisko35](https://github.com/manyaksisko35) | Proje iskeleti, CrudEkrani ve ortak bileşenler, ana pencere ve menü, beş kayıt ekranı, panel ve rapor ekranı, yedi raporun SQL sorguları ve Servis metotları. |
| Harun Dağtekin | [HarunDagtekin1907](https://github.com/HarunDagtekin1907) | Rapor ve CsvAktarici sınıfları, ücret ve terim kontrolleri, açık görev sınırı, görev tutarı ve proje maliyeti, ilgili sütunlar, CSV düğmesi ve panel kartlarından rapora geçiş. |

## Yapay Zekâ Kullanım Beyanı

Bu projede Claude (Anthropic) ve ChatGPT kullanılmıştır. Hangi özelliklerin ekleneceğine ve tasarım kararlarına grup olarak biz karar verdik; aşağıda hangi bölümlerde yapay zekânın nasıl kullanıldığı belirtilmiştir.

| Bölüm | Dosyalar | Yapay zekâ kullanımı |
| --- | --- | --- |
| Uygulama iskeleti | `kod/uygulama/gui/`, `kod/main.py` | Uygulamanın nasıl çalışacağını ve ilk yapısını (ekranlar, menü, ortak kayıt ekranı) Hasan Alp Güngör kurdu. |
| Arayüz | `kod/uygulama/gui/` | Görsel tasarım (tema, renkler, menü, kartlar, bildirimler), arama gecikmesi ve ekran önbelleği Claude ile yazıldı. |
| İş mantığı (OOP) | `kod/uygulama/modeller.py`, `kod/uygulama/servis.py`, `kod/uygulama/dogrulama.py` | İş akışını, iş kurallarını ve sınıf yapısını Hasan Alp Güngör ve Toprak Öz belirledi ve kodunu kendileri yazdı (kalıtım ağacı `Kayit → Kisi → Cevirmen / Yetkili`, doğrulamanın `dogrula()` metodunda hata mesajı döndürmesi, SQL'in tek bir `VeriTabani` sınıfında toplanması, modellerin ekleme ve güncellemede kullanılması). Harun Dağtekin küçük eklemelerde bulundu. |
| Veritabanı | `kod/uygulama/veritabani.py`, `kod/sql/` | Tabloları, ilişkileri ve kısıtları içeren veritabanı tasarımını Toprak Öz yaptı. MySQL'e geçiş, şema, örnek veriler, rapor sorguları ve `VeriTabani` sınıfı Claude ile yazıldı. |
| Ücret ve raporlar | `kod/uygulama/rapor.py`, `kod/uygulama/aktarici.py`, `kod/uygulama/servis.py`, `kod/uygulama/gui/`, `kod/sql/` | Çevirmen kelime ücreti, görev tutarı ve proje maliyeti; terim kontrolü, çevirmen başına 5 açık görev sınırı, `Rapor` ve `CsvAktarici` sınıfları, CSV'ye aktarma ve panel kartlarından rapor açma. Eklenecek özellikler ve kurallar grup tarafından belirlendi, sonuç grup tarafından test edildi. |
| Dokümantasyon | `README.md`, `docs/` | README ve ekran görüntüleri Claude ile hazırlandı. Görev dağılımı ve bu beyan güncellenirken ChatGPT'den destek alındı. |
| Sunum ve hazırlık | `sunum.pptx`, prova dokümanları | Slaytlar ve konuşmacı notları ChatGPT ile, kod anlatımı ve prova dokümanları Claude ile hazırlandı. |
