#interfejs_komunikacyjny
from db_connector import ZamowieniaDB

def dodaj_zamowienie_do_bazy(imie, nazwisko, adres, lista_zamowien, koszt_zakupu, status):
    db = ZamowieniaDB()
    
    dane = {
        "imie": imie,
        "nazwisko": nazwisko,
        "adres": adres,
        "lista_zamowien": lista_zamowien,
        "koszt_zakupu": koszt_zakupu,
        "status": status
    }
    
    #db.dodaj_zamowienie(dane)
