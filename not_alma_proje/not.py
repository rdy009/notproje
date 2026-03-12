from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QColorDialog, QMainWindow, QFileDialog, QMessageBox, QFontDialog
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QTimer, QDateTime
import sys
import os

class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        # Masaüstü yolunu otomatik bul
        self.masaustu_yolu = os.path.join(os.path.expanduser("~"), "Desktop")
        self.yedek_dosya_adi = os.path.join(self.masaustu_yolu, "Acil_Kayit_Notum.txt")
        
        ui_path = os.path.join(os.path.dirname(__file__), "not.ui")
        try:
            uic.loadUi(ui_path, self)
        except Exception as e:
            print(f"Arayüz dosyası yüklenemedi: {e}")
            sys.exit()
            
        self.title = "NOT ALMA - PDF & TXT Destekli"
        self.setWindowIcon(QIcon("notkapak.png"))
        self.InitWindow()

        # --- ESKİ NOTU GERİ YÜKLE ---
        self.notu_geri_yukle()

        # --- SAAT VE TARİH ZAMANLAYICI ---
        self.timer_saat = QTimer(self)
        self.timer_saat.timeout.connect(self.saat_guncelle)
        self.timer_saat.start(1000)
        self.saat_guncelle()

        # --- OTOMATİK KAYIT ---
        self.autosave_timer = QTimer(self)
        self.autosave_timer.setSingleShot(True)
        self.autosave_timer.timeout.connect(self.otomatik_kaydet)
        
        try:
            self.textEdit.textChanged.connect(self.yazi_degisti)
        except AttributeError:
            print("Hata: Designer'da 'textEdit' bulunamadı!")

    def InitWindow(self):
        self.setWindowTitle(self.title)
        try:
            self.pdf.triggered.connect(self.pdf_disa_aktar)
            self.TXTBUTON.triggered.connect(self.txt_disa_aktar)
            self.CIK2.triggered.connect(self.close) # Direk close() çağırarak çıkış olayını tetikle
            self.FONT.triggered.connect(self.font_degistir)
            self.renk.triggered.connect(self.renk_degistir)
            self.aciktema.toggled.connect(self.tema_degistir)
            self.kapali.toggled.connect(self.tema_degistir)
        except AttributeError as e:
            print(f"Bağlantı Hatası: {e}")

    def notu_geri_yukle(self):
        """Uygulama açıldığında masaüstündeki yedek dosyayı okur."""
        if os.path.exists(self.yedek_dosya_adi):
            try:
                with open(self.yedek_dosya_adi, "r", encoding="utf-8") as f:
                    self.textEdit.setPlainText(f.read())
                self.statusBar().showMessage("Eski notunuz başarıyla yüklendi.", 3000)
            except Exception as e:
                print(f"Not yükleme hatası: {e}")

    def yazi_degisti(self):
        self.autosave_timer.start(2000) 

    def otomatik_kaydet(self):
        """Yazı değiştikçe masaüstüne yedekler."""
        try:
            icerik = self.textEdit.toPlainText()
            with open(self.yedek_dosya_adi, "w", encoding="utf-8") as f:
                f.write(icerik)
            self.statusBar().showMessage("Masaüstüne yedeklendi...", 1500)
        except Exception as e:
            print(f"Kayıt hatası: {e}")

    def closeEvent(self, event):
        """Uygulama kapatılırken (X tuşu dahil) sorar ve kaydeder."""
        reply = QMessageBox.question(self, "Çıkış", "Notunuz masaüstüne kaydedilecek. Çıkmak istiyor musunuz?", 
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.otomatik_kaydet() # Son kez kaydet
            event.accept()
        else:
            event.ignore()

    def tema_degistir(self):
        if self.kapali.isChecked(): # Karanlık Tema
            # Renk isimlerinin başındaki # işaretleri kaldırıldı
            self.setStyleSheet("""
                QMainWindow { background-color: #2b2b2b; } 
                QTextEdit { background-color: #1e1e1e; color: white; border: 1px solid #3d3d3d; }
                QLabel { color: white; }
            """)
        else: # Açık Tema
            self.setStyleSheet("""
                QMainWindow { background-color: #f0f0f0; } 
                QTextEdit { background-color: white; color: black; }
                QLabel { color: black; }
            """)

    def saat_guncelle(self):
        su_an = QDateTime.currentDateTime()
        zaman_metni = su_an.toString("dd.MM.yyyy - HH:mm:ss")
        try:
            self.saat.setText(zaman_metni)
        except AttributeError:
            self.setWindowTitle(f"{self.title} | {zaman_metni}")

    def font_degistir(self):
        font, ok = QFontDialog.getFont()
        if ok: self.textEdit.setFont(font)

    def renk_degistir(self):
        color = QColorDialog.getColor()
        if color.isValid(): self.textEdit.setTextColor(color)

    def pdf_disa_aktar(self): pass
    def txt_disa_aktar(self): pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Window()
    win.show()
    sys.exit(app.exec_())