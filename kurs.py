import sqlite3  # SQLITE KÜTÜPHANESİ ENTEGRE EDİLDİ
import sys

from PyQt5.QtCore import QSize, Qt
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)


# --- VERİTABANI YARDIMCI FONKSİYONLARI ---
def veritabani_hazirla():
    """Program ilk açıldığında veritabanını ve tabloları hazırlar."""
    conn = sqlite3.connect("proedu.db")
    cursor = conn.cursor()

    # Dersler Tablosu
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS dersler (
            id INTEGER PRIMARY KEY,
            ad TEXT,
            egitmen TEXT,
            kategori TEXT,
            fiyat INTEGER,
            icon TEXT
        )
    """
    )

    # Öğrenciler Tablosu
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS ogrenciler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad TEXT,
            email TEXT
        )
    """
    )

    # Öğrenci - Ders İlişki Tablosu (Kayıtlar)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS ogrenci_dersleri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ogrenci_id INTEGER,
            ders_id INTEGER
        )
    """
    )

    # Eğer dersler tablosu boşsa varsayılan ders kataloğunu yükle
    cursor.execute("SELECT COUNT(*) FROM dersler")
    if cursor.fetchone()[0] == 0:
        varsayilan_dersler = [
            (1, "Python ile Veri Analizi", "Dr. Veri Bilgin", "Yazılım", 850, "🐍"),
            (2, "Modern Web Geliştirme (React)", "Müh. Kodcu Can", "Yazılım", 950, "⚛️"),
            (3, "Dijital Pazarlama Uzmanlığı", "Uzm. Reklam Ece", "Pazarlama", 450, "📈"),
            (4, "Siber Güvenlik Temelleri", "Beyaz Şapkalı Mert", "Bilişim", 1200, "🛡️"),
            (5, "UI/UX Tasarım İlkeleri", "Des. Çizim Su", "Tasarım", 700, "🎨"),
            (6, "İngilizce İş Konuşmaları", "Prof. Dilber Sayın", "Dil", 300, "🌍"),
            (7, "Mobil Oyun Geliştirme (Unity)", "Gamer Emre", "Oyun", 1100, "🎮"),
            (8, "Finansal Okuryazarlık", "Ekon. Para Birimi", "Finans", 500, "💰")
        ]
        cursor.executemany(
            "INSERT INTO dersler (id, ad, egitmen, kategori, fiyat, icon) VALUES (?, ?, ?, ?, ?, ?)",
            varsayilan_dersler,
        )

    # Eğer öğrenciler tablosu boşsa varsayılan öğrencileri yükle
    cursor.execute("SELECT COUNT(*) FROM ogrenciler")
    if cursor.fetchone()[0] == 0:
        varsayilan_ogrenciler = [
            ("Deniz Aras", "deniz@proedu.com"),
            ("Buse Yılmaz", "buse@proedu.com")
        ]
        cursor.executemany(
            "INSERT INTO ogrenciler (ad, email) VALUES (?, ?)",
            varsayilan_ogrenciler,
        )

    conn.commit()
    conn.close()


# --- MODEL KATMANI (DÜZELTİLDİ) ---
class Ders:
    def __init__(self, d_id, ad, egitmen, kategori, fiyat, icon="📘"):
        self.ders_id = d_id
        self.ad = ad
        self.egitmen = egitmen  
        self.kategori = kategori
        self.fiyat = fiyat
        self.icon = icon

class Ogrenci:
    def __init__(self, o_id, ad, email):
        self.ogrenci_id = o_id
        self.ad = ad
        self.email = email
        self.kayitli_dersler = []


# --- MODERN DERS KART GÖRÜNÜMÜ ---
class DersKartiWidget(QWidget):
    def __init__(self, ders, parent=None):
        super().__init__(parent)
        self.ders = ders
        self.init_ui()

    def init_ui(self):
        kart_layout = QHBoxLayout(self)
        kart_layout.setContentsMargins(15, 10, 15, 10)
        kart_layout.setSpacing(15)

        lbl_icon = QLabel(self.ders.icon)
        lbl_icon.setStyleSheet("font-size: 28px; background-color: #f1f2f6; padding: 10px; border-radius: 12px;")
        lbl_icon.setFixedSize(55, 55)
        lbl_icon.setAlignment(Qt.AlignCenter)

        metin_container = QWidget()
        metin_container.setStyleSheet("background: transparent;")
        metin_layout = QVBoxLayout(metin_container)
        metin_layout.setContentsMargins(0, 0, 0, 0)
        metin_layout.setSpacing(4)

        lbl_ad = QLabel(self.ders.ad)
        lbl_ad.setStyleSheet("font-size: 15px; font-weight: bold; color: #2d3436; background: transparent; border: none;")
        
        lbl_detay = QLabel(f"👨‍🏫 {self.ders.egitmen}  •  🏷️ {self.ders.kategori}")
        lbl_detay.setStyleSheet("font-size: 12px; color: #7f8c8d; font-weight: 500; background: transparent; border: none;")

        metin_layout.addWidget(lbl_ad)
        metin_layout.addWidget(lbl_detay)

        lbl_fiyat = QLabel(f"{self.ders.fiyat} ₺")
        lbl_fiyat.setStyleSheet("""
            font-size: 14px; font-weight: bold; color: #2ecc71; 
            background-color: #e8f8f0; padding: 8px 14px; border-radius: 20px;
        """)
        lbl_fiyat.setAlignment(Qt.AlignCenter)

        kart_layout.addWidget(lbl_icon, 0)
        kart_layout.addWidget(metin_container, 1)
        kart_layout.addWidget(lbl_fiyat, 0, Qt.AlignVCenter)


# --- DERS ETİKETLERİNİ PANELDE GÖSTEREN HÜCRE BİLEŞENİ ---
class DerslerHucreWidget(QWidget):
    def __init__(self, dersler, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: transparent; border: none;")
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 8, 10, 8)
        self.main_layout.setSpacing(8)
        self.main_layout.setAlignment(Qt.AlignVCenter)

        if not dersler:
            lbl_bos = QLabel("📚 Henüz ders ataması yapılmadı")
            lbl_bos.setStyleSheet("font-size: 13px; color: #b2bec3; font-style: italic; background: transparent; border: none;")
            self.main_layout.addWidget(lbl_bos)
            return

        satir = QHBoxLayout()
        satir.setSpacing(8)
        satir.setAlignment(Qt.AlignLeft)
        self.main_layout.addLayout(satir)

        for i, ders in enumerate(dersler):
            if i > 0 and i % 2 == 0:  
                satir = QHBoxLayout()
                satir.setSpacing(8)
                satir.setAlignment(Qt.AlignLeft)
                self.main_layout.addLayout(satir)

            lbl = QLabel(f"{ders.icon} {ders.ad}")
            lbl.setStyleSheet("""
                background-color: #e8f8f0; color: #27ae60; font-size: 12px; 
                font-weight: 600; padding: 6px 12px; border-radius: 8px;
                border: 1px solid #d4f4e2;
            """)
            satir.addWidget(lbl)
        
        self.main_layout.addStretch(0)


# --- ÖZEL TASARLANMIŞ MODERN DERS SEÇİM PENCERESİ (DIALOG) ---
class ModernDersSecimDialog(QDialog):
    def __init__(self, ogrenci_adi, ders_listesi, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(420, 280)
        self.secilen_ders = None
        self.ders_listesi = ders_listesi

        self.container = QFrame(self)
        self.container.setGeometry(10, 10, 400, 260)
        self.container.setStyleSheet("QFrame { background-color: #ffffff; border-radius: 20px; }")
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 4)
        self.container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        lbl_title = QLabel("Ders Tanımlama Paneli")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e272e; background: transparent; border: none;")
        
        lbl_sub = QLabel(f"🔄 {ogrenci_adi} için atanacak dersi seçin:")
        lbl_sub.setStyleSheet("font-size: 13px; color: #7f8c8d; background: transparent; border: none;")

        self.combo_ders = QComboBox()
        self.combo_ders.addItems([d.ad for d in self.ders_listesi])
        self.combo_ders.setStyleSheet("""
            QComboBox {
                border: 2px solid #f1f2f6; border-radius: 10px;
                padding: 10px; background: #f8f9fa; font-size: 13px; color: #2d3436;
            }
            QComboBox::drop-down { border: none; width: 30px; }
            QComboBox::down-arrow { image: none; border-left: 5px solid transparent; border-right: 5px solid transparent; border-top: 5px solid #7f8c8d; margin-right: 10px; }
            QComboBox QAbstractItemView { border: 1px solid #f1f2f6; background-color: white; selection-background-color: #2ecc71; selection-color: white; border-radius: 10px; padding: 5px; }
        """)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        btn_cancel = QPushButton("İptal Et")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton { background: #f1f2f6; color: #57606f; border-radius: 10px; font-weight: bold; padding: 12px; border: none; }
            QPushButton:hover { background: #e4e7eb; }
        """)
        btn_cancel.clicked.connect(self.reject)

        btn_confirm = QPushButton("✓ Atamayı Tamamla")
        btn_confirm.setCursor(Qt.PointingHandCursor)
        btn_confirm.setStyleSheet("""
            QPushButton { background: #1e272e; color: white; border-radius: 10px; font-weight: bold; padding: 12px; border: none; }
            QPushButton:hover { background: #2ecc71; }
        """)
        btn_confirm.clicked.connect(self.accept_selection)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_confirm)

        layout.addWidget(lbl_title)
        layout.addWidget(lbl_sub)
        layout.addWidget(self.combo_ders)
        layout.addStretch()
        layout.addLayout(btn_layout)

    def accept_selection(self):
        self.secilen_ders = self.combo_ders.currentText()
        self.accept()


# --- ADMINISTRATOR GİRİŞ SİSTEMİ ---
class GirisEkrani(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(450, 550)
        
        self.container = QFrame(self)
        self.container.setGeometry(10, 10, 430, 530)
        self.container.setStyleSheet("QFrame { background-color: #ffffff; border-radius: 30px; }")
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25); shadow.setColor(QColor(0, 0, 0, 80)); shadow.setOffset(0)
        self.container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(40, 40, 40, 40)

        self.lbl_head = QLabel("ProEdu")
        self.lbl_head.setStyleSheet("font-size: 32px; font-weight: bold; color: #1e272e; margin-bottom: 5px;")
        self.lbl_head.setAlignment(Qt.AlignCenter)
        
        self.lbl_sub = QLabel("Yönetici panelini açmak için kimliğinizi doğrulayın")
        self.lbl_sub.setStyleSheet("color: #7f8c8d; font-size: 14px; margin-bottom: 20px;")
        self.lbl_sub.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.lbl_head)
        layout.addWidget(self.lbl_sub)
        layout.addStretch(1)

        input_style = """
            QLineEdit {
                border: 2px solid #f1f2f6; border-radius: 12px;
                padding: 14px; background: #f8f9fa; font-size: 14px;
            }
            QLineEdit:focus { border: 2px solid #2ecc71; background: white; }
        """
        self.u_input = QLineEdit(placeholderText="Kullanıcı Adı")
        self.p_input = QLineEdit(placeholderText="Şifre")
        self.p_input.setEchoMode(QLineEdit.Password)
        
        self.u_input.setStyleSheet(input_style)
        self.p_input.setStyleSheet(input_style)

        self.btn_submit = QPushButton("Giriş Yap")
        self.btn_submit.setCursor(Qt.PointingHandCursor)
        self.btn_submit.setStyleSheet("""
            QPushButton { 
                background: #1e272e; color: white; padding: 15px; 
                border-radius: 12px; font-weight: bold; font-size: 14px; margin-top: 10px;
            }
            QPushButton:hover { background: #2f3542; }
        """)
        self.btn_submit.clicked.connect(self.check_auth)

        self.btn_close = QPushButton("Uygulamadan Çık")
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.setStyleSheet("color: #95a5a6; border: none; margin-top: 15px; font-size: 12px;")
        self.btn_close.clicked.connect(self.reject)

        layout.addWidget(self.u_input)
        layout.addSpacing(5)
        layout.addWidget(self.p_input)
        layout.addWidget(self.btn_submit)
        layout.addWidget(self.btn_close)
        layout.addStretch(1)

    def check_auth(self):
        u, p = self.u_input.text(), self.p_input.text()
        if u == "admin" and p == "admin": self.accept()
        else: QMessageBox.critical(self, "Hata", "Kullanıcı adı veya şifre hatalı!")


# --- ANA KONTROL MERKEZİ (DASHBOARD) ---
class ProEduDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.dersler = []
        self.ogrenciler = []
        self.init_ui()

    def veritabani_verilerini_yukle(self):
        """Veritabanındaki güncel dersleri, öğrencileri ve kayıt ilişkilerini çeker."""
        conn = sqlite3.connect("proedu.db")
        cursor = conn.cursor()

        # 1. Dersleri Belleğe Yükle
        cursor.execute("SELECT id, ad, egitmen, kategori, fiyat, icon FROM dersler")
        self.dersler = []
        for row in cursor.fetchall():
            self.dersler.append(Ders(row[0], row[1], row[2], row[3], row[4], row[5]))

        # 2. Öğrencileri Belleğe Yükle
        cursor.execute("SELECT id, ad, email FROM ogrenciler")
        self.ogrenciler = []
        tum_ogrenciler = cursor.fetchall()

        for o_id, ad, email in tum_ogrenciler:
            ogrenci_obj = Ogrenci(o_id, ad, email)
            
            # Öğrencinin aldığı ders ilişkilerini sorgula
            cursor.execute("SELECT ders_id FROM ogrenci_dersleri WHERE ogrenci_id = ?", (o_id,))
            alinan_ders_idler = [row[0] for row in cursor.fetchall()]
            
            # İlişkili ders nesnelerini öğrenciye ekle
            for d_id in alinan_ders_idler:
                ders_obj = next((d for d in self.dersler if d.ders_id == d_id), None)
                if ders_obj:
                    ogrenci_obj.kayitli_dersler.append(ders_obj)
            
            self.ogrenciler.append(ogrenci_obj)

        conn.close()

    def init_ui(self):
        self.setWindowTitle("ProEdu Dashboard")
        self.resize(1250, 820)
        self.setStyleSheet("background-color: #f8f9fa;")
        
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # --- SIDEBAR ---
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(260)
        self.sidebar.setStyleSheet("background-color: #1e272e;")
        side_lay = QVBoxLayout(self.sidebar)
        side_lay.setContentsMargins(20, 40, 20, 20)

        logo = QLabel("PRO-EDU")
        logo.setStyleSheet("color: white; font-size: 24px; font-weight: 800; letter-spacing: 2px; margin-bottom: 40px;")
        logo.setAlignment(Qt.AlignCenter)
        side_lay.addWidget(logo)

        menu_btn_style = """
            QPushButton {
                color: rgba(255, 255, 255, 0.8); text-align: left; padding: 15px;
                border-radius: 10px; border: none; font-size: 14px; font-weight: 600;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.1); color: white; }
            QPushButton:checked { background-color: white; color: #1e272e; }
        """
        self.btn_d_list = QPushButton("  📊 Ders & Eğitmen Kataloğu")
        self.btn_d_list.setCheckable(True); self.btn_d_list.setChecked(True)
        self.btn_d_list.setStyleSheet(menu_btn_style)
        
        self.btn_manage = QPushButton("  👥 Öğrenci Yönetimi")
        self.btn_manage.setCheckable(True)
        self.btn_manage.setStyleSheet(menu_btn_style)

        side_lay.addWidget(self.btn_d_list)
        side_lay.addWidget(self.btn_manage)
        side_lay.addStretch()

        self.btn_logout = QPushButton("  🚪 Oturumu Kapat")
        self.btn_logout.setStyleSheet("color: #ff4757; text-align: left; padding: 15px; border: none; font-weight: bold;")
        self.btn_logout.clicked.connect(self.logout)
        side_lay.addWidget(self.btn_logout)

        self.main_layout.addWidget(self.sidebar)

        # --- İÇERİK ALANI ---
        self.stack = QStackedWidget()
        
        # Sayfa 1: Ders Kataloğu
        self.p_dersler = QWidget()
        d_lay = QVBoxLayout(self.p_dersler)
        d_lay.setContentsMargins(40, 40, 40, 40)
        
        lbl_t1 = QLabel("Ders & Eğitmen Kataloğu")
        lbl_t1.setStyleSheet("font-size: 26px; font-weight: bold; color: #2d3436; margin-bottom: 20px;")
        
        self.list_view = QListWidget()
        self.list_view.setFocusPolicy(Qt.NoFocus)
        self.list_view.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
            QListWidget::item { background: white; border-radius: 16px; margin-bottom: 12px; border: 1px solid #eef0f2; }
            QListWidget::item:hover { background: #fafbfc; }
        """)
        d_lay.addWidget(lbl_t1)
        d_lay.addWidget(self.list_view)

        # Sayfa 2: Öğrenci Yönetimi
        self.p_admin = QWidget()
        a_lay = QVBoxLayout(self.p_admin)
        a_lay.setContentsMargins(40, 40, 40, 40)
        a_lay.setSpacing(20)

        lbl_t2 = QLabel("Öğrenci Kayıt & Takip Sistemi")
        lbl_t2.setStyleSheet("font-size: 26px; font-weight: bold; color: #2d3436;")
        a_lay.addWidget(lbl_t2)

        # Hızlı Kayıt Formu
        form_bar = QFrame()
        form_bar.setStyleSheet("QFrame { background: white; border-radius: 16px; border: 1px solid #eef0f2; }")
        fb_layout = QHBoxLayout(form_bar)
        fb_layout.setContentsMargins(20, 15, 20, 15)
        fb_layout.setSpacing(15)

        lbl_fb_title = QLabel("Hızlı Kayıt:")
        lbl_fb_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #57606f;")

        input_style = """
            QLineEdit {
                padding: 10px 14px; border: 2px solid #f1f2f6; border-radius: 10px;
                background: #f8f9fa; font-size: 13px;
            }
            QLineEdit:focus { border: 2px solid #2ecc71; background: white; }
        """
        self.in_name = QLineEdit(placeholderText="Öğrenci Adı Soyadı")
        self.in_mail = QLineEdit(placeholderText="E-posta Adresi")
        self.in_name.setStyleSheet(input_style)
        self.in_mail.setStyleSheet(input_style)

        btn_add = QPushButton("💾 Öğrenciyi Kaydet")
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.setFixedSize(160, 40)
        btn_add.setStyleSheet("""
            QPushButton { background: #2ecc71; color: white; border-radius: 10px; font-weight: bold; font-size: 13px; border: none; }
            QPushButton:hover { background: #27ae60; }
        """)
        btn_add.clicked.connect(self.add_student)

        fb_layout.addWidget(lbl_fb_title)
        fb_layout.addWidget(self.in_name, 2)
        fb_layout.addWidget(self.in_mail, 2)
        fb_layout.addWidget(btn_add, 0)
        a_lay.addWidget(form_bar)

        # Liste Kabı Panel
        list_container = QFrame()
        list_container.setStyleSheet("QFrame { background: white; border-radius: 16px; border: 1px solid #eef0f2; }")
        lc_layout = QVBoxLayout(list_container)
        lc_layout.setContentsMargins(20, 20, 20, 20)

        lbl_lc_title = QLabel("Mevcut Kayıtlı Öğrenciler ve Ders Durumları")
        lbl_lc_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #2d3436; margin-bottom: 15px;")
        lc_layout.addWidget(lbl_lc_title)

        # Tablo Alanı
        self.student_table = QTableWidget()
        self.student_table.setColumnCount(3)
        self.student_table.setHorizontalHeaderLabels(["Öğrenci Bilgileri", "Kayıtlı Olduğu Dersler", "İşlemler"])
        self.student_table.setSelectionMode(QAbstractItemView.NoSelection)
        self.student_table.setFocusPolicy(Qt.NoFocus)
        self.student_table.setShowGrid(False)
        self.student_table.setStyleSheet("""
            QTableWidget { border: none; background-color: transparent; }
            QTableWidget::item { background: transparent; border: none; }
            QHeaderView::section { 
                background-color: #f8f9fa; color: #7f8c8d; font-weight: bold; 
                font-size: 13px; padding: 12px; border: none; text-align: left;
            }
        """)
        
        header = self.student_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        self.student_table.setColumnWidth(0, 280) 
        header.setSectionResizeMode(1, QHeaderView.Stretch) 
        header.setSectionResizeMode(2, QHeaderView.Fixed)
        self.student_table.setColumnWidth(2, 140) 
        
        self.student_table.verticalHeader().setVisible(False)

        lc_layout.addWidget(self.student_table)
        a_lay.addWidget(list_container, 1)

        self.stack.addWidget(self.p_dersler)
        self.stack.addWidget(self.p_admin)
        self.main_layout.addWidget(self.stack)

        self.btn_d_list.clicked.connect(lambda: self.change_page(0))
        self.btn_manage.clicked.connect(lambda: self.change_page(1))
        
        self.refresh_ui()

    def change_page(self, index):
        self.stack.setCurrentIndex(index)
        self.btn_d_list.setChecked(index == 0)
        self.btn_manage.setChecked(index == 1)

    def refresh_ui(self):
        # Arayüz güncellenmeden önce veritabanındaki en güncel verileri çekiyoruz
        self.veritabani_verilerini_yukle()

        # Üst Ders Kataloğu Yenileme
        self.list_view.clear()
        for d in self.dersler:
            item = QListWidgetItem()
            item.setSizeHint(QSize(0, 85))
            kart_widget = DersKartiWidget(d)
            self.list_view.addItem(item)
            self.list_view.setItemWidget(item, kart_widget)

        # Alt Öğrenci Tablosunu Yenileme
        self.student_table.setRowCount(len(self.ogrenciler))
        for row, o in enumerate(self.ogrenciler):
            profil_widget = QWidget()
            profil_widget.setStyleSheet("background: transparent; border: none;")
            profil_lay = QVBoxLayout(profil_widget)
            profil_lay.setContentsMargins(15, 12, 15, 12)
            profil_lay.setSpacing(4)
            
            lbl_ad = QLabel(f"👤 {o.ad}")
            lbl_ad.setStyleSheet("font-size: 15px; font-weight: bold; color: #2d3436; background: transparent; border: none;")
            lbl_mail = QLabel(f"   ✉️ {o.email}")
            lbl_mail.setStyleSheet("font-size: 12px; color: #7f8c8d; background: transparent; border: none;")
            
            profil_lay.addWidget(lbl_ad)
            profil_lay.addWidget(lbl_mail)
            self.student_table.setCellWidget(row, 0, profil_widget)

            dersler_widget = DerslerHucreWidget(o.kayitli_dersler)
            self.student_table.setCellWidget(row, 1, dersler_widget)

            buton_widget = QWidget()
            buton_widget.setStyleSheet("background: transparent; border: none;")
            buton_lay = QHBoxLayout(buton_widget)
            buton_lay.setContentsMargins(10, 10, 10, 10)
            
            btn_assign = QPushButton("＋ Ders Ata")
            btn_assign.setCursor(Qt.PointingHandCursor)
            btn_assign.setFixedSize(110, 36)
            btn_assign.setStyleSheet("""
                QPushButton {
                    background-color: #1e272e; color: white; border-radius: 10px;
                    font-size: 12px; font-weight: bold; border: none;
                }
                QPushButton:hover { background-color: #2ecc71; }
            """)
            btn_assign.clicked.connect(lambda checked, student=o: self.assign_lesson_direct(student))
            buton_lay.addWidget(btn_assign)
            self.student_table.setCellWidget(row, 2, buton_widget)

            # Satır Dikey Boyut Yönetimi
            ders_sayisi = len(o.kayitli_dersler)
            if ders_sayisi <= 2:
                self.student_table.setRowHeight(row, 85) 
            else:
                kat_sayisi = (ders_sayisi // 2) + (1 if ders_sayisi % 2 != 0 else 0)
                self.student_table.setRowHeight(row, 50 + (kat_sayisi * 38))

    def add_student(self):
        name = self.in_name.text().strip()
        email_val = self.in_mail.text().strip()
        if name and email_val:
            # VERİTABANINA ÖĞRENCİ EKLEME
            conn = sqlite3.connect("proedu.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO ogrenciler (ad, email) VALUES (?, ?)",
                (name, email_val),
            )
            conn.commit()
            conn.close()

            self.in_name.clear()
            self.in_mail.clear()
            self.refresh_ui()
            QMessageBox.information(self, "Başarılı", f"'{name}' sisteme başarıyla eklendi.")
        else:
            QMessageBox.warning(self, "Hata", "Lütfen tüm alanları doldurun.")

    def assign_lesson_direct(self, student):
        dialog = ModernDersSecimDialog(student.ad, self.dersler, self)
        if dialog.exec_() == QDialog.Accepted and dialog.secilen_ders:
            choice = dialog.secilen_ders
            lesson = next(d for d in self.dersler if d.ad == choice)
            
            if lesson.ders_id not in [d.ders_id for d in student.kayitli_dersler]:
                # VERİTABANINA İLİŞKİ KAYDI EKLEME
                conn = sqlite3.connect("proedu.db")
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO ogrenci_dersleri (ogrenci_id, ders_id) VALUES (?, ?)",
                    (student.ogrenci_id, lesson.ders_id),
                )
                conn.commit()
                conn.close()

                self.refresh_ui()
            else:
                QMessageBox.warning(self, "Uyarı", "Bu ders öğrenciye zaten atanmış.")

    def logout(self):
        self.close()
        main()


def main():
    veritabani_hazirla()  # Uygulama ayağa kalkarken veritabanı şemasını hazırlar
    login = GirisEkrani()
    if login.exec_() == QDialog.Accepted:
        global ex
        ex = ProEduDashboard()
        ex.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    main()
    sys.exit(app.exec_())