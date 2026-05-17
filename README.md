# 🎓 ProEdu | Gelişmiş Kurs ve Öğrenci Yönetim Sistemi

ProEdu, eğitim kurumları, kurs merkezleri veya akademiler için özel olarak geliştirilmiş; ders müfredatlarını, eğitmen kadrosunu ve öğrenci kayıt/ders atama süreçlerini uçtan uca yöneten **Python & PyQt5** tabanlı modern bir otomasyon sistemidir.

SQLite ilişkisel veritabanı altyapısı sayesinde tüm verileri yerelde güvenli bir şekilde saklar ve gelişmiş arayüzüyle operasyonel yükü en aza indirir.

---

## ✨ Öne Çıkan Özellikler

* 🔒 **Yetkili Giriş Paneli:** Eğitim yöneticileri ve adminler için şık, güvenli ve modern animasyonlu kimlik doğrulama ekranı.
* 📚 **Ders & Müfredat Yönetimi:** Sisteme yeni dersler, eğitmenler, kategoriler ve fiyat bilgileri ekleme; mevcut eğitimleri listeleme.
* 👥 **Öğrenci Kayıt ve Takip Sistemi:** Kursa katılan öğrencilerin bilgilerini dinamik olarak sisteme kaydetme ve listeleme.
* 🔄 **Dinamik Ders Atama Operasyonları:** Öğrencileri seçerek onlara özel pencereler (Dialog) aracılığıyla anlık ders tanımlama ve ilişkilendirme sistemi.
* 💾 **Akıllı SQLite Altyapısı:** Program ilk kez çalıştırıldığında `dersler`, `ogrenciler` ve çoklu ilişkiyi sağlayan `ogrenci_dersleri` tablolarını otomatik olarak hazırlar.
* 🎨 **Üst Düzey UI/UX Tasarımı:** Gölgelendirme efektleri (QGraphicsDropShadowEffect), özel QSS kodları ve koyu/açık kontrast dengesine sahip estetik arayüz.

---

## 📸 Ekran Görüntüleri

### 1. Yönetici Giriş Ekranı
Sistemin güvenliğini sağlayan, merkezi konumlandırılmış modern ve minimalist giriş arayüzü.
> **Varsayılan Giriş Bilgileri:** `Kullanıcı Adı: admin` | `Şifre: admin`

![Yönetici Girişi](assets/foto1.png)

---

### 2. Kurs ve Ders Kataloğu
Sistemde aktif olan tüm derslerin, eğitmenlerin ve ücretlerin listelendiği dinamik ana gösterge paneli.

![Kurs ve Ders Kataloğu](assets/foto2.png)

---

### 3. Öğrenci Yönetimi ve Ders Atama Paneli
Öğrenci profillerinin yönetildiği, öğrencilere yeni kursların tanımlandığı ve kayıt ilişkilerinin kontrol edildiği operasyon merkezi.

![Öğrenci Yönetimi](assets/foto3.png)

---

## 🛠️ Kullanılan Teknolojiler

* **Programlama Dili:** Python 3.x
* **Arayüz Çatısı (GUI):** PyQt5 (QWidgets, QStackedWidget, QTableWidget, QGraphicsDropShadowEffect)
* **Veritabanı:** SQLite3 (İlişkisel yerel veritabanı)

---

## 🚀 Kurulum ve Çalıştırma

Projeyi yerel bilgisayarınızda çalıştırmak için aşağıdaki adımları takip edebilirsiniz:

### 1. Depoyu Klonlayın
```bash
git clone [https://github.com/kullanici-adi/ProEdu.git](https://github.com/kullanici-adi/ProEdu.git)
cd ProEdu
