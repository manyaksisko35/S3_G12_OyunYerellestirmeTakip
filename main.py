from tkinter import Tk, messagebox

from uygulama.gui.ana_pencere import AnaPencere
from uygulama.servis import Servis
from uygulama.veritabani import VeritabaniHatasi


def main():
    try:
        servis = Servis()
    except VeritabaniHatasi as hata:
        # Bozuk veri dosyasının üzerine yazılmasın diye uygulama açılmaz
        kok = Tk()
        kok.withdraw()
        messagebox.showerror("Veri Dosyası Hatası", str(hata), parent=kok)
        kok.destroy()
        return
    AnaPencere(servis=servis).mainloop()


if __name__ == "__main__":
    main()
