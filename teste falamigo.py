import threading
import json
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.graphics import Color, RoundedRectangle, Ellipse, Rectangle, PushMatrix, PopMatrix, Scale
from kivy.animation import Animation
from kivy.properties import NumericProperty, StringProperty
from kivy.utils import get_color_from_hex
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior 

# Tenta carregar o motor de voz (TTS)
try:
    from plyer import tts
    HAS_TTS = True
except:
    HAS_TTS = False

# --- CONFIGURAÇÕES ---
COLORS = {
    'bg_light': '#E3F2FD',
    'white': '#FFFFFF',
    'text_dark': '#2C3E50',
    'accent': '#3498DB',
    'dino_green': '#2ECC71',
    'mic_red': '#E74C3C'
}

# Dados globais inicializados
DATA = {
    'nome': 'Usuário',
    'dias_praticando': 15,
    'sequencia': 5,
    'nivel': 3,
    'xp': 40,
    'usos_totais': 127,
    'stats': {'ESSENCIAIS': 45, 'SENTIMENTOS': 30, 'PESSOAS': 0}
}

VOCABULARIO = {
    'ESSENCIAIS': [
        ('ÁGUA', '💧', '#5DADE2'),
        ('COMIDA', '🍎', '#EC7063'),
        ('BANHEIRO', '🚽', '#AF7AC5'),
        ('DORMIR', '😴', '#5499C7'),
    ],
    'SENTIMENTOS': [
        ('FELIZ', '😊', '#F4D03F'),
        ('TRISTE', '😢', '#3498DB'),
        ('BRAVO', '😠', '#E67E22'),
    ],
    'PESSOAS': [
        ('PAI', '👨', '#BB8FCE'),
        ('MÃE', '👩', '#F1948A'),
        ('AVÔ', '👴', '#85C1E9'),
        ('AVÓ', '👵', '#F8C471'),
    ]
}

class StatCard(BoxLayout):
    def __init__(self, icon, value, label, **kwargs):
        super().__init__(orientation='vertical', padding=dp(10), spacing=dp(2), **kwargs)
        self.add_widget(Label(text=icon, font_size=sp(24)))
        self.add_widget(Label(text=str(value), font_size=sp(18), bold=True, color=get_color_from_hex(COLORS['text_dark'])))
        self.add_widget(Label(text=label, font_size=sp(11), color=get_color_from_hex(COLORS['text_dark']), halign='center'))
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self.rect = RoundedRectangle(radius=[dp(15)])
        self.bind(pos=self._update_rect, size=self._update_rect)
    def _update_rect(self, ins, val):
        self.rect.pos = ins.pos
        self.rect.size = ins.size

class WordCard(ButtonBehavior, BoxLayout):
    scale = NumericProperty(1.0)
    def __init__(self, word, emoji, color_hex, category, callback, **kwargs):
        super().__init__(**kwargs)
        self.word = word
        self.category = category
        self.callback = callback
        self.card_color = get_color_from_hex(color_hex)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = dp(150)
        self.add_widget(Label(text=emoji, font_size=sp(45), size_hint_y=0.6))
        self.add_widget(Label(text=word, font_size=sp(22), bold=True, color=get_color_from_hex(COLORS['text_dark'])))
        self.bind(pos=self.draw, size=self.draw, scale=self.draw)
    def draw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            PushMatrix()
            Scale(self.scale, self.scale, 1, origin=(self.center_x, self.center_y, 0))
            Color(*self.card_color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(20)])
            PopMatrix()
    def on_press(self): Animation(scale=0.9, duration=0.1).start(self)
    def on_release(self): 
        Animation(scale=1.0, duration=0.1).start(self)
        self.callback(self.word, self.category)

class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.main_layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        with self.canvas.before:
            Color(*get_color_from_hex(COLORS['bg_light']))
            self.bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        # Título do App
        self.main_layout.add_widget(Label(
            text="[b][color=#3498DB]FALA COMIGO[/color][/b]",
            markup=True, font_size=sp(28), size_hint_y=None, height=dp(50)
        ))

        # Configuração de Nome
        name_box = BoxLayout(size_hint_y=None, height=dp(45), spacing=dp(10))
        self.name_input = TextInput(text=DATA['nome'], multiline=False, hint_text="Nome da criança", font_size=sp(16))
        btn_save = Button(text="Salvar", background_color=get_color_from_hex(COLORS['accent']), size_hint_x=0.3)
        btn_save.bind(on_release=self.update_name)
        name_box.add_widget(self.name_input)
        name_box.add_widget(btn_save)
        self.main_layout.add_widget(name_box)

        # Saudação dinâmica
        self.hello_label = Label(
            text=f"Olá, {DATA['nome']}! 👋\n[size=14sp]Cada palavra é uma vitória![/size]",
            markup=True, color=get_color_from_hex(COLORS['text_dark']),
            size_hint_y=None, height=dp(50), halign='center'
        )
        self.main_layout.add_widget(self.hello_label)

        # Grid Stats
        grid = GridLayout(cols=2, spacing=dp(10), size_hint_y=0.35)
        grid.add_widget(StatCard("📅", DATA['dias_praticando'], "dias"))
        grid.add_widget(StatCard("🔥", DATA['sequencia'], "seguidos"))
        grid.add_widget(StatCard("⭐", f"Nível {DATA['nivel']}", f"{DATA['xp']}%"))
        grid.add_widget(StatCard("💬", DATA['usos_totais'], "usos"))
        self.main_layout.add_widget(grid)

        # Mic Pulsante
        mic_area = BoxLayout(orientation='vertical', size_hint_y=0.25)
        self.mic_btn = Button(text="🔴\nFalar", background_color=(0,0,0,0), bold=True, halign='center')
        with self.mic_btn.canvas.before:
            Color(*get_color_from_hex(COLORS['mic_red']))
            self.mic_circ = Ellipse()
        self.mic_btn.bind(pos=self._update_mic, size=self._update_mic, on_press=self.talk_now)
        mic_area.add_widget(self.mic_btn)
        self.main_layout.add_widget(mic_area)
        
        # Nav
        nav = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        nav.add_widget(Button(text="📚 Vocabulário", background_color=get_color_from_hex(COLORS['accent']), on_release=lambda x: self.change_screen('vocab')))
        nav.add_widget(Button(text="📊 Relatório", background_color=get_color_from_hex(COLORS['dino_green']), on_release=lambda x: self.change_screen('stats')))
        self.main_layout.add_widget(nav)
        
        self.add_widget(self.main_layout)
        anim = Animation(opacity=0.4, duration=0.8) + Animation(opacity=1.0, duration=0.8)
        anim.repeat = True
        anim.start(self.mic_btn)

    def update_name(self, *args):
        novo_nome = self.name_input.text.strip()
        if novo_nome:
            DATA['nome'] = novo_nome
            self.hello_label.text = f"Olá, {novo_nome}! 👋\n[size=14sp]Cada palavra é uma vitória![/size]"

    def _update_bg(self, *args): self.bg.pos = self.pos; self.bg.size = self.size
    def _update_mic(self, ins, val):
        s = dp(70); self.mic_circ.pos = (ins.center_x - s/2, ins.y + dp(5)); self.mic_circ.size = (s, s)
    def change_screen(self, name): self.manager.current = name
    def talk_now(self, *args): 
        if HAS_TTS: threading.Thread(target=lambda: tts.speak("Estou ouvindo!")).start()

class VocabScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        with self.layout.canvas.before:
            Color(*get_color_from_hex(COLORS['bg_light'])); Rectangle(pos=(0,0), size=(2000,2000))
        
        header = BoxLayout(size_hint_y=0.2)
        self.bubble = Label(text="O QUE VOCÊ QUER?", color=(0,0,0,1), bold=True, halign='center')
        with self.bubble.canvas.before:
            Color(1,1,1,1); self.b_rect = RoundedRectangle(radius=[dp(15)])
        self.bubble.bind(pos=self._up_b, size=self._up_b)
        header.add_widget(self.bubble); header.add_widget(Label(text="🦖", font_size=sp(60)))
        self.layout.add_widget(header)

        self.tabs = BoxLayout(size_hint_y=None, height=dp(45), spacing=dp(5))
        for cat in VOCABULARIO.keys():
            btn = ToggleButton(text=cat, group='c', state='down' if cat=='ESSENCIAIS' else 'normal', on_release=lambda x, c=cat: self.load(c))
            self.tabs.add_widget(btn)
        self.layout.add_widget(self.tabs)

        self.grid = GridLayout(cols=2, spacing=dp(15), size_hint_y=None); self.grid.bind(minimum_height=self.grid.setter('height'))
        scroll = ScrollView(); scroll.add_widget(self.grid)
        self.layout.add_widget(scroll)
        
        self.layout.add_widget(Button(text="Voltar", size_hint_y=None, height=dp(45), on_release=lambda x: setattr(self.manager, 'current', 'dash')))
        self.add_widget(self.layout); self.load('ESSENCIAIS')

    def _up_b(self, ins, val): self.b_rect.pos = ins.pos; self.b_rect.size = ins.size
    def load(self, cat):
        self.grid.clear_widgets()
        for w, e, c in VOCABULARIO[cat]: self.grid.add_widget(WordCard(w, e, c, cat, self.speak))
    def speak(self, w, cat):
        self.bubble.text = f"EU QUERO: {w}"
        App.get_running_app().update_stats(cat)
        if HAS_TTS: threading.Thread(target=lambda: tts.speak(w)).start()

class StatsScreen(Screen):
    def on_pre_enter(self):
        self.layout.clear_widgets()
        self.draw_stats()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(20))
        with self.canvas.before: Color(1,1,1,1); Rectangle(pos=(0,0), size=(2000,2000))
        self.add_widget(self.layout)

    def draw_stats(self):
        self.layout.add_widget(Label(text=f"📊 Relatório: {DATA['nome']}", font_size=sp(20), bold=True, color=(0,0,0,1)))
        for cat, val in DATA['stats'].items():
            box = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(50))
            box.add_widget(Label(text=f"{cat}: {val} usos", color=(0,0,0,1), font_size=sp(14)))
            with box.canvas:
                Color(0.9,0.9,0.9,1); Rectangle(pos=(dp(20), 0), size=(dp(300), dp(10)))
                Color(*get_color_from_hex(COLORS['dino_green'])); Rectangle(pos=(dp(20), 0), size=(dp(min(val*2, 300)), dp(10)))
            self.layout.add_widget(box)
        self.layout.add_widget(Button(text="Voltar", size_hint_y=None, height=dp(50), on_release=lambda x: setattr(self.manager, 'current', 'dash')))

class FalaMigoApp(App):
    def build(self):
        sm = ScreenManager(transition=FadeTransition())
        sm.add_widget(DashboardScreen(name='dash'))
        sm.add_widget(VocabScreen(name='vocab'))
        sm.add_widget(StatsScreen(name='stats'))
        return sm

    def update_stats(self, category):
        DATA['stats'][category] = DATA['stats'].get(category, 0) + 1
        DATA['usos_totais'] += 1
        try:
            with open("relatorio_dino.txt", "w") as f:
                f.write(f"RELATORIO DE USO - {DATA['nome']}\n")
                f.write(f"Total de cliques: {DATA['usos_totais']}\n")
                f.write(json.dumps(DATA['stats'], indent=4))
        except: pass

if __name__ == '__main__': FalaMigoApp().run()