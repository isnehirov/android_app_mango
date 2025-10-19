from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.behaviors import ButtonBehavior
from kivy.core.window import Window
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import Screen

from dBurger1 import dBurger1Screen
from dBurger2 import dBurger2Screen
from dBurger3 import dBurger3Screen
from dBurger4 import dBurger4Screen
from dSalatka1 import dSalatka1Screen
from dSalatka2 import dSalatka2Screen
from dSalatka3 import dSalatka3Screen
from dSalatka4 import dSalatka4Screen
from dNapoj1 import dNapoj1Screen
from dNapoj2 import dNapoj2Screen
from dNapoj3 import dNapoj3Screen
from dNapoj4 import dNapoj4Screen

from koszyk_ekran import CartScreen

Window.clearcolor = (0, 0, 0, 0)
Window.size = (360, 720)


class ImageButton(ButtonBehavior, Image):
    def __init__(self, **kwargs):
        super(ImageButton, self).__init__(**kwargs)
        self.allow_stretch = True
        self.keep_ratio = True


class KategoriaLayout(BoxLayout):
    def __init__(self, screen_manager, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.screen_manager = screen_manager

        root_layout = FloatLayout()

        background = Image(
            source='gradient.png',
            allow_stretch=True,
            keep_ratio=False,
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0}
        )
        root_layout.add_widget(background)

        content_layout = BoxLayout(orientation='vertical',
                                   padding=10,
                                   spacing=10,
                                   size_hint=(0.9, 0.9),
                                   pos_hint={'center_x': 0.5, 'center_y': 0.5})

        header_layout = BoxLayout(size_hint=(1, 0.1), spacing=10)

        header_label = Label(
            text="[b]ManGo[/b]\nZamów swoje ulubione jedzenie!",
            markup=True,
            font_size=24,
            color=(0, 0, 0, 1),
            halign='left',
            valign='middle',
            size_hint=(0.8, 1)
        )
        header_layout.add_widget(header_label)

        bag_button = ImageButton(
            source='images/shopping_bag.png',
            size_hint=(0.2, 1)
        )
        bag_button.bind(on_press=self.open_shopping_bag_screen)
        header_layout.add_widget(bag_button)

        content_layout.add_widget(header_layout)

        filter_layout = BoxLayout(size_hint=(1, 0.1), spacing=10)
        filter_buttons = ['Burgery', 'Salatki', 'Napoje']
        for category in filter_buttons:
            btn = Button(
                text=category,
                background_color=(1, 0, 0, 1),
                color=(1, 1, 1, 1)
            )
            btn.bind(on_press=lambda instance, cat=category: self.update_menu(cat))
            filter_layout.add_widget(btn)
        content_layout.add_widget(filter_layout)

        self.burger_grid = GridLayout(cols=2, spacing=10, size_hint=(1, 0.65))
        content_layout.add_widget(self.burger_grid)

        back_button = Button(
            text='Powrót do poprzedniego menu',
            size_hint=(1, None),
            height=50,
            background_color=(0.5, 0.4, 0.1, 1),
            color=(1, 1, 1, 1),
            font_size='16sp'
        )
        back_button.bind(on_press=self.go_back_to_splash)
        content_layout.add_widget(back_button)

        root_layout.add_widget(content_layout)
        self.add_widget(root_layout)

        self.update_menu('Burgery')

    def update_menu(self, category):
        self.burger_grid.clear_widgets()

        if category == 'Burgery':
            items = [
                ("burger1", "images/burger1.png"),
                ("burger2", "images/burger2.png"),
                ("burger3", "images/burger3.png"),
                ("burger4", "images/burger4.png"),
            ]
        elif category == 'Salatki':
            items = [
                ("salatka1", "images/salatka1.png"),
                ("salatka2", "images/salatka2.png"),
                ("salatka3", "images/salatka3.png"),
                ("salatka4", "images/salatka4.png")
            ]
        elif category == 'Napoje':
            items = [
                ("napoj1", "images/napoj1.png"),
                ("napoj2", "images/napoj2.png"),
                ("napoj3", "images/napoj3.png"),
                ("napoj4", "images/napoj4.png")
            ]
        else:
            items = []

        for screen_key, item_image in items:
            item_box = BoxLayout(orientation='vertical', spacing=5)
            img_btn = ImageButton(source=item_image, size_hint=(1, 0.8))
            img_btn.bind(on_press=lambda instance, key=screen_key: self.open_specific_screen(key))
            item_box.add_widget(img_btn)
            self.burger_grid.add_widget(item_box)

    def open_specific_screen(self, screen_key):
        if self.screen_manager.has_screen(screen_key):
            self.screen_manager.current = screen_key
            return

        screen_map = {
            'burger1': dBurger1Screen(name='burger1'),
            'burger2': dBurger2Screen(name='burger2'),
            'burger3': dBurger3Screen(name='burger3'),
            'burger4': dBurger4Screen(name='burger4'),
            'salatka1': dSalatka1Screen(name='salatka1'),
            'salatka2': dSalatka2Screen(name='salatka2'),
            'salatka3': dSalatka3Screen(name='salatka3'),
            'salatka4': dSalatka4Screen(name='salatka4'),
            'napoj1': dNapoj1Screen(name='napoj1'),
            'napoj2': dNapoj2Screen(name='napoj2'),
            'napoj3': dNapoj3Screen(name='napoj3'),
            'napoj4': dNapoj4Screen(name='napoj4'),
        }

        if screen_key in screen_map:
            self.screen_manager.add_widget(screen_map[screen_key])
            self.screen_manager.current = screen_key

    def open_shopping_bag_screen(self, instance):
        if not self.screen_manager.has_screen('cart'):
            cart_screen = CartScreen(name='cart')
            self.screen_manager.add_widget(cart_screen)
        self.screen_manager.current = 'cart'

    def go_back_to_splash(self, instance):
        if self.screen_manager.has_screen('splash'):
            self.screen_manager.current = 'splash'


class KategoriaScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = KategoriaLayout(screen_manager=self.manager)
        self.add_widget(self.layout)

    def on_enter(self):
        self.layout.screen_manager = self.manager

