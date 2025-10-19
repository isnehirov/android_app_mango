from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.image import Image
from kivy.properties import NumericProperty
from kivy.clock import Clock
import sqlite3
import os

TESTOWE_SALDO = 2600


class QuantityBox(BoxLayout):
    quantity = NumericProperty(1)

    def __init__(self, item_id, update_callback, initial_qty, **kwargs):
        super().__init__(**kwargs)
        self.item_id = item_id
        self.quantity = initial_qty
        self.update_callback = update_callback
        self.orientation = 'horizontal'
        self.spacing = 10
        self.size_hint_y = None
        self.height = 40

        self.btn_minus = Button(text='-', size_hint=(None, 1), width=40)
        self.btn_minus.bind(on_press=self.decrease)

        self.lbl = Label(text=str(self.quantity), size_hint=(None, 1), width=40, color=(0, 0, 0, 1))

        self.btn_plus = Button(text='+', size_hint=(None, 1), width=40)
        self.btn_plus.bind(on_press=self.increase)

        self.add_widget(self.btn_minus)
        self.add_widget(self.lbl)
        self.add_widget(self.btn_plus)

    def decrease(self, instance):
        if self.quantity > 1:
            self.quantity -= 1
            self.lbl.text = str(self.quantity)
            self.update_callback(self.item_id, self.quantity)

    def increase(self, instance):
        self.quantity += 1
        self.lbl.text = str(self.quantity)
        self.update_callback(self.item_id, self.quantity)


class CartScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.total_label = None
        self.balance_label = None
        self.name_input = None
        self.address_input = None
        self.notification = None
        self.items_box = None
        self.items = []
        self.build_ui()

    def build_ui(self):
        root_layout = FloatLayout()

        background = Image(
            source='gradient.png',
            allow_stretch=True,
            keep_ratio=False,
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0}
        )
        root_layout.add_widget(background)

        content = BoxLayout(orientation='vertical', padding=10, spacing=10, size_hint=(0.95, 0.95), pos_hint={"center_x": 0.5, "center_y": 0.5})

        header = Label(text='Koszyk', font_size=24, size_hint=(1, None), height=40, color=(0, 0, 0, 1))
        content.add_widget(header)

        scroll = ScrollView(size_hint=(1, 0.5))
        self.items_box = BoxLayout(orientation='vertical', size_hint_y=None)
        self.items_box.bind(minimum_height=self.items_box.setter('height'))
        scroll.add_widget(self.items_box)
        content.add_widget(scroll)

        self.name_input = TextInput(hint_text="Imię i nazwisko", size_hint=(1, None), height=40)
        self.address_input = TextInput(hint_text="Adres dostawy", size_hint=(1, None), height=40)
        content.add_widget(self.name_input)
        content.add_widget(self.address_input)

        total_box = BoxLayout(orientation='horizontal', size_hint=(1, None), height=30, spacing=20)

        self.balance_label = Label(
            text=f"Saldo: {TESTOWE_SALDO} PLN",
            font_size=16,
            color=(0, 0, 0, 1),
            size_hint=(0.5, 1),
            halign='left',
            valign='middle'
        )
        self.balance_label.bind(size=lambda lbl, sz: setattr(lbl, 'text_size', sz))

        self.total_label = Label(
            text='Suma: 0 PLN',
            font_size=16,
            color=(0, 0, 0, 1),
            size_hint=(0.5, 1),
            halign='right',
            valign='middle'
        )
        self.total_label.bind(size=lambda lbl, sz: setattr(lbl, 'text_size', sz))

        total_box.add_widget(self.balance_label)
        total_box.add_widget(self.total_label)
        content.add_widget(total_box)

        self.notification = Label(text='', size_hint=(1, None), height=30, color=(0, 0.6, 0, 1), opacity=0)
        content.add_widget(self.notification)

        btn_back = Button(
            text='PRZYWRÓĆ DO POPRZEDNIEGO EKRANU',
            size_hint=(1, None),
            height=40,
            background_normal='',
            background_color=(0.5, 0.5, 0.5, 1),
            color=(1, 1, 1, 1),
            font_size=16
        )
        btn_back.bind(on_press=self.go_back)
        content.add_widget(btn_back)

        btn_order = Button(
            text='ZAMÓW I ZAPŁAĆ',
            size_hint=(1, None),
            height=50,
            font_size=18,
            background_normal='',
            background_color=(1, 0, 0, 1),
            color=(1, 1, 1, 1)
        )
        btn_order.bind(on_press=self.place_order)
        content.add_widget(btn_order)

        root_layout.add_widget(content)
        self.add_widget(root_layout)
        self.load_items()

    def go_back(self, instance):
        self.manager.current = 'kategoria'  

    def load_items(self):
        self.items_box.clear_widgets()
        self.items = []
        self.total = 0

        db_path = os.path.join(os.path.dirname(__file__), 'koszyk.db')
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT key_id, nazwa, cena, ilosc FROM koszyk")
        for row in c.fetchall():
            item_id, name, price, qty = row

            box = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=5)

            name_label = Label(
                text=name,
                size_hint=(0.45, 1),
                color=(0, 0, 0, 1),
                text_size=(150, None),
                halign='left',
                valign='middle',
                shorten=True,
                shorten_from='right'
            )
            name_label.bind(size=lambda lbl, sz: setattr(lbl, 'text_size', (sz[0], None)))

            price_label = Label(
                text=f"{int(price)} PLN",
                size_hint=(0.2, 1),
                color=(0, 0, 0, 1),
                halign='left',
                valign='middle'
            )

            qbox = QuantityBox(item_id, self.update_quantity, qty)

            box.add_widget(name_label)
            box.add_widget(price_label)
            box.add_widget(qbox)

            self.items_box.add_widget(box)

            self.items.append((item_id, price, qty))
            self.total += price
        conn.close()
        self.update_total_label()

    def update_quantity(self, item_id, new_qty):
        db_path = os.path.join(os.path.dirname(__file__), 'koszyk.db')
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT cena FROM koszyk WHERE key_id=?", (item_id,))
        original_price = c.fetchone()[0]
        price_per_unit = original_price / new_qty if new_qty != 0 else 0
        new_price = price_per_unit * new_qty

        c.execute("UPDATE koszyk SET ilosc=?, cena=? WHERE key_id=?", (new_qty, new_price, item_id))
        conn.commit()
        conn.close()
        self.load_items()

    def update_total_label(self):
        db_path = os.path.join(os.path.dirname(__file__), 'koszyk.db')
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT SUM(cena) FROM koszyk")
        total = c.fetchone()[0] or 0
        conn.close()
        self.total_label.text = f"Suma: {int(total)} PLN"

    def place_order(self, instance):
        name = self.name_input.text.strip()
        address = self.address_input.text.strip()

        if not name or not address:
            self.show_notification("Uzupełnij wszystkie dane!")
            return

        db_path_koszyk = os.path.join(os.path.dirname(__file__), 'koszyk.db')
        db_path_zamowienia = os.path.join(os.path.dirname(__file__), 'zamowienia.db')

        conn_k = sqlite3.connect(db_path_koszyk)
        conn_z = sqlite3.connect(db_path_zamowienia)
        ck = conn_k.cursor()
        cz = conn_z.cursor()

        ck.execute("SELECT nazwa, cena, ilosc FROM koszyk")
        zamowienia = ck.fetchall()

        if not zamowienia:
            self.show_notification("Koszyk jest pusty!")
            conn_k.close()
            conn_z.close()
            return

        suma_cena = sum([item[1] for item in zamowienia])
        suma_ilosc = sum([item[2] for item in zamowienia])
        lista_nazw = [item[0] for item in zamowienia]
        nazwy_polaczone = ", ".join(lista_nazw)

        if suma_cena > TESTOWE_SALDO:
            self.show_notification("Niewystarczające środki!")
            conn_k.close()
            conn_z.close()
            return

        cz.execute('''CREATE TABLE IF NOT EXISTS zamowienia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nazwa TEXT,
            cena REAL,
            ilosc INTEGER,
            imie TEXT,
            adres TEXT
        )''')

        cz.execute('INSERT INTO zamowienia (nazwa, cena, ilosc, imie_nazwisko, adres) VALUES (?, ?, ?, ?, ?)',
                   (nazwy_polaczone, suma_cena, suma_ilosc, name, address))
        conn_z.commit()

        ck.execute('DELETE FROM koszyk')
        conn_k.commit()

        conn_k.close()
        conn_z.close()

        self.show_notification("Zamówienie złożone!")
        self.load_items()
        self.name_input.text = ''
        self.address_input.text = ''

    def show_notification(self, message):
        self.notification.text = message
        self.notification.opacity = 1
        Clock.schedule_once(self.hide_notification, 2)

    def hide_notification(self, dt):
        self.notification.opacity = 0
