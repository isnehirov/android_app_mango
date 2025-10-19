import sqlite3
from kivy.app import App
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout

from Kategoria import KategoriaScreen


class SplashScreen(FloatLayout):
    def __init__(self, screen_manager, **kwargs):
        super().__init__(**kwargs)
        self.screen_manager = screen_manager

        Window.size = (360, 720)

        self.bg = Image(source='gradient.png',
                        allow_stretch=True,
                        keep_ratio=False)
        self.add_widget(self.bg)

        self.logo_layout = BoxLayout(orientation='vertical',
                                     padding=40,
                                     spacing=20,
                                     size_hint=(1, 0.6),
                                     pos_hint={'center_x': 0.5, 'center_y': 0.6})

        self.title = Label(text='[b]ManGo[/b]',
                           markup=True,
                           font_size='40sp',
                           color=(1, 1, 1, 1),
                           size_hint=(1, 0.2),
                           halign='center',
                           valign='middle')
        self.logo_layout.add_widget(self.title)

        self.mango_icon = Image(source='MangoIcon.png',
                                size_hint=(None, None),
                                size=(100, 100),
                                pos_hint={'center_x': 0.5})
        self.logo_layout.add_widget(self.mango_icon)

        self.bottom_text = Label(text='Food Delivery Service',
                                 font_size='16sp',
                                 color=(1, 1, 1, 1),
                                 size_hint=(1, 0.2),
                                 pos_hint={'center_x': 0.5})
        self.logo_layout.add_widget(self.bottom_text)
        self.add_widget(self.logo_layout)
        
        self.bottom_text = Label(text='Twórce:\n1) Ivan Snehirov,\n2) Tsimafei Zelianeuski,\n3) Illia Voinov',
                                 font_size='14sp',
                                 color=(1, 1, 1, 1),
                                 size_hint=(1, 0.2),
                                 pos_hint={'center_x': 0.5})
        self.logo_layout.add_widget(self.bottom_text)

        self.button_layout = BoxLayout(orientation='vertical',
                                       spacing=10,
                                       size_hint=(0.8, None),
                                       height=120,
                                       pos_hint={'center_x': 0.5, 'y': 0.05})

        self.order_button = Button(text='Złóż zamówienie',
                                   size_hint=(1, None),
                                   height=50,
                                   background_color=(1, 0.75, 0.3, 1),
                                   color=(1, 1, 1, 1),
                                   font_size='16sp')
        self.order_button.bind(on_press=self.go_to_kategoria)

        self.admin_button = Button(text='Panel administratora',
                                   size_hint=(1, None),
                                   height=50,
                                   background_color=(1, 0.6, 0.1, 1),
                                   color=(1, 1, 1, 1),
                                   font_size='16sp')
        self.admin_button.bind(on_press=self.go_to_admin_panel)

        self.button_layout.add_widget(self.order_button)
        self.button_layout.add_widget(self.admin_button)

        self.add_widget(self.button_layout)

    def go_to_admin_panel(self, instance):
        self.screen_manager.current = 'admin'

    def go_to_kategoria(self, instance):
        self.screen_manager.current = 'kategoria'


class AdminPanel(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        header = Label(text='[b]Panel administratora[/b]',
                       markup=True,
                       font_size='24sp',
                       size_hint=(1, None),
                       height=50,
                       color=(1, 1, 1, 1),
                       halign='center',
                       valign='middle')
        layout.add_widget(header)

        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=10, size_hint_y=None, padding=10)
        grid.bind(minimum_height=grid.setter('height'))

        try:
            conn = sqlite3.connect('zamowienia.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, nazwa, cena, ilosc, imie_nazwisko, adres FROM zamowienia")
            rows = cursor.fetchall()
            conn.close()

            for row in rows:
                row_text = (
                    f"[b]ID:[/b] {row[0]}\n"
                    f"[b]Nazwa:[/b] {row[1]}\n"
                    f"[b]Cena:[/b] {row[2]} zł\n"
                    f"[b]Ilość:[/b] {row[3]}\n"
                    f"[b]Klient:[/b] {row[4]}\n"
                    f"[b]Adres:[/b] {row[5]}"
                )

                label = Label(
                    text=row_text,
                    markup=True,
                    size_hint_y=None,
                    size_hint_x=1,
                    height=150,
                    halign='left',
                    valign='top',
                    color=(1, 1, 1, 1)
                )

                label.bind(
                    width=lambda instance, value: setattr(instance, 'text_size', (value, None))
                )

                grid.add_widget(label)

        except Exception as e:
            error_label = Label(text=f"Błąd: {str(e)}",
                                color=(1, 0, 0, 1),
                                size_hint_y=None,
                                height=40)
            grid.add_widget(error_label)

        scroll.add_widget(grid)
        layout.add_widget(scroll)

        back_button = Button(text='Powrót do menu',
                             size_hint=(1, None),
                             height=50,
                             background_color=(0.4, 0.2, 0.1, 1),
                             color=(1, 1, 1, 1),
                             font_size='16sp')
        back_button.bind(on_press=self.back_to_menu)
        layout.add_widget(back_button)

        self.add_widget(layout)

    def back_to_menu(self, instance):
        self.manager.current = 'splash'


class ManGoApp(App):
    def build(self):
        sm = ScreenManager(transition=FadeTransition())

        splash_screen = SplashScreen(screen_manager=sm)
        splash = Screen(name='splash')
        splash.add_widget(splash_screen)
        sm.add_widget(splash)

        admin_panel = AdminPanel(name='admin')
        sm.add_widget(admin_panel)

        kategoria_screen = KategoriaScreen(name='kategoria')
        sm.add_widget(kategoria_screen)

        return sm


if __name__ == '__main__':
    ManGoApp().run()
