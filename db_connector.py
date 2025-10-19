import sqlite3

class ZamowieniaDB:
    def __init__(self, db_path='zamowienia.db'):
        self.db_path = db_path

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def dodaj_zamowienie(self, zamowienie: dict):
        conn = self._connect()
        cursor = conn.cursor()
        query = '''
        INSERT INTO zamowienia (imie, nazwisko, adres, lista_zamowien, koszt_zakupu, status)
        VALUES (:imie, :nazwisko, :adres, :lista_zamowien, :koszt_zakupu, :status)
        '''
        cursor.execute(query, zamowienie)
        conn.commit()
        conn.close()
        print("Zamówienie zostało dodane.")

    def pobierz_zamowienia(self):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM zamowienia")
        wynik = cursor.fetchall()
        conn.close()
        return wynik

    def pobierz_zamowienie_po_id(self, key_id: int):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM zamowienia WHERE key_id = ?", (key_id,))
        wynik = cursor.fetchone()
        conn.close()
        return wynik

