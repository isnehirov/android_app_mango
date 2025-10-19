from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.properties import NumericProperty
from kivy.clock import Clock
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.floatlayout import FloatLayout
import sqlite3
import os

# Konfiguracja okna
Window.clearcolor = (1, 1, 1, 1)
Window.size = (360, 720)

# Komponent selektora ilości
class QuantitySelector(BoxLayout):
    quantity = NumericProperty(1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.spacing = 10
        self.size_hint = (None, None)
        self.height = 40
        self.width = 120

        self.decrease = Button(
            text='-',
            size_hint=(None, 1),
            width=40,
            background_normal='',
            background_color=(1, 0.3, 0.3, 1),
            color=(1, 1, 1, 1)
        )
        self.decrease.bind(on_press=self.decrease_quantity)

        self.label = Label(
            text=str(self.quantity),
            size_hint=(None, 1),
            width=40,
            color=(0, 0, 0, 1)
        )

        self.increase = Button(
            text='+',
            size_hint=(None, 1),
            width=40,
            background_normal='',
            background_color=(0.2, 0.8, 0.4, 1),
            color=(1, 1, 1, 1)
        )
        self.increase.bind(on_press=self.increase_quantity)

        self.add_widget(self.decrease)
        self.add_widget(self.label)
        self.add_widget(self.increase)

    def decrease_quantity(self, instance):
        if self.quantity > 1:
            self.quantity -= 1
            self.label.text = str(self.quantity)

    def increase_quantity(self, instance):
        self.quantity += 1
        self.label.text = str(self.quantity)

# Funkcja dodająca dane do bazy SQLite
def dodaj_do_bazy(nazwa, cena, ilosc):
    db_path = os.path.join(os.path.dirname(__file__), 'koszyk.db')
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    try:
        c.execute('''CREATE TABLE IF NOT EXISTS koszyk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nazwa TEXT,
            cena REAL,
            ilosc INTEGER
        )''')

        suma = cena * ilosc
        c.execute('INSERT INTO koszyk (nazwa, ilosc, cena) VALUES (?, ?, ?)', (nazwa, ilosc, suma))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Błąd bazy danych: {e}")
    finally:
        conn.close()

# Klasa ekranu produktu
class dSalatka4Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(self.build_ui())

    def build_ui(self):
        root = FloatLayout()

        # Tło
        background = Image(
            source='gradient.png',
            allow_stretch=True,
            keep_ratio=False,
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0}
        )
        root.add_widget(background)

        layout = BoxLayout(orientation='vertical', padding=20, spacing=15, size_hint=(1, 1))
        root.add_widget(layout)

        # Przycisk powrotu
        back_button = Button(
            text='< Powrót',
            size_hint=(None, None),
            size=(100, 40),
            background_normal='',
            background_color=(0.7, 0.7, 0.7, 1),
            color=(0, 0, 0, 1)
        )

        def go_back(instance):
            self.manager.current = 'kategoria'

        back_button.bind(on_press=go_back)
        layout.add_widget(back_button)

        # Obrazek produktu
        layout.add_widget(Image(source='images/dSalatka4.png', size_hint=(1, 0.45)))

        # Nazwa i czas
        layout.add_widget(Label(
            text='Salatka letnia',
            font_size=20,
            bold=True,
            color=(0, 0, 0, 1),
            size_hint=(1, None),
            height=30
        ))

        layout.add_widget(Label(
            text='14 mins',
            font_size=14,
            color=(0.4, 0.4, 0.4, 1),
            size_hint=(1, None),
            height=20
        ))

        # Opis
        description = (
            "Nasza letnia sałatka to eksplozja świeżości i kolorów — "
            "soczyste pomidory, chrupiący ogórek i cebulka w lekkim winegrecie."
            "Idealna na upalne dni, by dodać sobie energii i ochłodzić się naturalnie!"
        )
        scroll = ScrollView(size_hint=(1, 0.25))
        desc_label = Label(
            text=description,
            font_size=14,
            color=(0, 0, 0, 1),
            halign='left',
            valign='top',
            size_hint_y=None,
            text_size=(320, None)
        )
        desc_label.bind(texture_size=lambda l, s: setattr(l, 'height', s[1]))
        scroll.add_widget(desc_label)
        layout.add_widget(scroll)

        # Cena i ilość
        price_and_quantity = BoxLayout(orientation='horizontal', size_hint=(1, None), height=50, spacing=20)

        price_label = Button(
            text="32 PLN",
            background_normal='',
            background_color=(1, 0.3, 0.2, 1),
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            size=(100, 40)
        )

        self.quantity_selector = QuantitySelector()
        price_and_quantity.add_widget(price_label)
        price_and_quantity.add_widget(Widget())
        price_and_quantity.add_widget(self.quantity_selector)

        layout.add_widget(price_and_quantity)

        # Powiadomienie
        self.notification = Label(
            text='',
            size_hint=(1, None),
            height=30,
            color=(0, 0.6, 0, 1),
            opacity=0
        )
        layout.add_widget(self.notification)

        # Przycisk "Dodaj do koszyka"
        add_button = Button(
            text='Dodaj do koszyka',
            size_hint=(1, None),
            height=50,
            font_size=18,
            background_normal='',
            background_color=(0.15, 0.1, 0.1, 1),
            color=(1, 1, 1, 1)
        )

        def on_add(instance):
            nazwa = 'Sałatka z makaronem i mozzarellą'
            cena = 32
            ilosc = self.quantity_selector.quantity
            dodaj_do_bazy(nazwa, cena, ilosc)
            self.show_notification(f'Dodano {ilosc} x {nazwa} do koszyka!')

        add_button.bind(on_press=on_add)
        layout.add_widget(add_button)

        return root

    def show_notification(self, message):
        self.notification.text = message
        self.notification.opacity = 1
        Clock.schedule_once(self.hide_notification, 2)

    def hide_notification(self, dt):
        self.notification.opacity = 0

