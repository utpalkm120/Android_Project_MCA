import asyncio
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.text import DEFAULT_FONT, LabelBase
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.properties import ListProperty, StringProperty
from kivy.resources import resource_find

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.dropdown import DropDown
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.widget import Widget

from kivy.lang import Builder
from languages import LANGUAGES, values
from googletrans import Translator

BASE_DIR = Path(__file__).parent
WINDOWS_FONTS_DIR = Path("C:/Windows/Fonts")


class CardBox(BoxLayout):
    pass


class SoftTextInput(TextInput):
    pass


class RoundedButton(Button):
    bg_color = ListProperty([0.16, 0.50, 0.46, 1])
    fg_color = ListProperty([1, 1, 1, 1])


def register_app_font():
    hindi_font_candidates = [
        BASE_DIR / "fonts" / "Nirmala.ttc",
        WINDOWS_FONTS_DIR / "Nirmala.ttc",
        BASE_DIR / "fonts" / "NotoSansDevanagari-Regular.ttf",
    ]
    arabic_regular_candidates = [
        WINDOWS_FONTS_DIR / "tahoma.ttf",
        WINDOWS_FONTS_DIR / "arial.ttf",
        BASE_DIR / "fonts" / "NotoNaskhArabic-Regular.ttf",
        BASE_DIR / "fonts" / "NotoSansArabic-Regular.ttf",
    ]
    arabic_bold_candidates = [
        WINDOWS_FONTS_DIR / "tahomabd.ttf",
        WINDOWS_FONTS_DIR / "arialbd.ttf",
        BASE_DIR / "fonts" / "NotoNaskhArabic-Bold.ttf",
        BASE_DIR / "fonts" / "NotoSansArabic-Bold.ttf",
    ]
    arabic_italic_candidates = [
        WINDOWS_FONTS_DIR / "ariali.ttf",
        WINDOWS_FONTS_DIR / "segoeuii.ttf",
        BASE_DIR / "fonts" / "NotoSansArabic-Regular.ttf",
    ]
    arabic_bolditalic_candidates = [
        WINDOWS_FONTS_DIR / "arialbi.ttf",
        WINDOWS_FONTS_DIR / "segoeuiz.ttf",
        BASE_DIR / "fonts" / "NotoSansArabic-Bold.ttf",
    ]
    bengali_font_candidates = [
        WINDOWS_FONTS_DIR / "Vrinda.ttf",
        WINDOWS_FONTS_DIR / "Nirmala.ttc",
        BASE_DIR / "fonts" / "NotoSansBengali-Regular.ttf",
    ]
    regular_candidates = [
        *hindi_font_candidates,
        *arabic_regular_candidates,
        *bengali_font_candidates,
        WINDOWS_FONTS_DIR / "Nirmala.ttc",
        BASE_DIR / "fonts" / "NotoSans-Regular.ttf",
        BASE_DIR / "fonts" / "DejaVuSans.ttf",
    ]
    bold_candidates = [
        *hindi_font_candidates,
        *arabic_bold_candidates,
        WINDOWS_FONTS_DIR / "Vrinda.ttf",
        *bengali_font_candidates,
        WINDOWS_FONTS_DIR / "Nirmala.ttc",
        BASE_DIR / "fonts" / "NotoSans-Bold.ttf",
        BASE_DIR / "fonts" / "DejaVuSans-Bold.ttf",
    ]
    italic_candidates = [
        *hindi_font_candidates,
        *arabic_italic_candidates,
        *bengali_font_candidates,
        WINDOWS_FONTS_DIR / "Nirmala.ttc",
        BASE_DIR / "fonts" / "NotoSans-Italic.ttf",
        BASE_DIR / "fonts" / "DejaVuSans-Oblique.ttf",
    ]
    bolditalic_candidates = [
        *hindi_font_candidates,
        *arabic_bolditalic_candidates,
        *bengali_font_candidates,
        WINDOWS_FONTS_DIR / "Nirmala.ttc",
        BASE_DIR / "fonts" / "NotoSans-BoldItalic.ttf",
        BASE_DIR / "fonts" / "DejaVuSans-BoldOblique.ttf",
    ]

    def pick_font(candidates, fallback=None):
        for font_path in candidates:
            if font_path.exists():
                return str(font_path)
        return fallback

    regular_font = pick_font(regular_candidates, resource_find("Roboto-Regular.ttf"))
    if not regular_font:
        return DEFAULT_FONT

    bold_font = pick_font(bold_candidates, resource_find("Roboto-Bold.ttf")) or regular_font
    italic_font = pick_font(italic_candidates, resource_find("Roboto-Italic.ttf")) or regular_font
    bolditalic_font = pick_font(bolditalic_candidates, resource_find("Roboto-BoldItalic.ttf")) or bold_font

    # Replace Kivy's default font family so widgets inherit it automatically.
    LabelBase.register(
        name=DEFAULT_FONT,
        fn_regular=regular_font,
        fn_bold=bold_font,
        fn_italic=italic_font,
        fn_bolditalic=bolditalic_font,
    )
    return DEFAULT_FONT



class ScreenTransition(Button):
  def __init__(self, screen, direction='up', goal='home', **kwargs):
      super().__init__(**kwargs)
      self.screen = screen
      self.direction = direction
      self.goal = goal
  def on_press(self):
      self.screen.manager.transition.direction = self.direction
      self.screen.manager.current = self.goal
 
 
class MainScr(Screen):
  app_font_name = StringProperty("Roboto")

  def __init__(self, **kwargs):
      super().__init__(**kwargs)
      vl = BoxLayout(orientation='vertical', padding=[dp(24), dp(28), dp(24), dp(28)], spacing=dp(14))
      vl.add_widget(Widget(size_hint_y=0.45))
      vl.add_widget(Label(
          text="PyLator",
          font_size='44sp',
          bold=True,
          color=(0.10, 0.23, 0.21, 1),
          font_name=self.app_font_name,
          size_hint=(1, None),
          height=dp(74)
      ))
      vl.add_widget(Label(
          text="Translate instantly across languages",
          font_size='18sp',
          color=(0.18, 0.31, 0.28, 1),
          size_hint=(1, None),
          height=dp(36),
          font_name=self.app_font_name
      ))
      vl.add_widget(Label(
          text="Co-Produced by \n Utpal Mahato - 241001271212 \n Sajid Hossain - 241001271204\n  Vedika Agarwal - 241001271090\n Sanskar Chakraborty - 241001271091\n Aryan Roushan - 241001271094 \n Shreyoshi Mal - 241001271135",
          font_size='10sp',
          color=(0.18, 0.31, 0.28, 1),
          halign='center',
          valign='middle',
          size_hint=(1, None),
          height=dp(114),
          font_name=self.app_font_name
      ))
  
      vl.add_widget(ScreenTransition(
          self,
          direction='up',
          goal='home',
          text="Start Translating",
          size_hint=(0.78, None),
          height=dp(52),
          pos_hint={'center_x': 0.5},
          background_normal='',
          background_color=(0.16, 0.50, 0.46, 1),
          color=(1, 1, 1, 1),
          font_size='20sp'
      ))
      vl.add_widget(Widget(size_hint_y=0.55))
      self.add_widget(vl)
      
        
class Home(Screen):
    app_font_name = StringProperty("Roboto")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tts_sound = None
        self._tts_temp_path = None
        self.initUI()        
        
    def initUI(self):
        # Header
        self.title = Label(
            text="PyLator",
            font_size='38sp',
            bold=True,
            color=(0.10, 0.23, 0.21, 1),
            font_name=self.app_font_name,
            size_hint=(1, None),
            height=dp(56),
            halign='center',
            valign='middle'
        )
        self.title.bind(size=self._sync_label_text_size)
        self.subtitle = Label(
            text="Tap a language, type your text, and translate",
            font_size='15sp',
            color=(0.24, 0.36, 0.33, 1),
            size_hint=(1, None),
            height=dp(28),
            font_name=self.app_font_name,
            halign='center',
            valign='middle'
        )
        self.subtitle.bind(size=self._sync_label_text_size)

        # Dropdown containers
        self.input_option = DropDown()
        self.output_option = DropDown()
        
        # Action buttons
        self.btn_reverse = RoundedButton(
            text='Swap',
            on_press=self.reverse_text,
            size_hint=(0.27, None),
            height=dp(46),
            pos_hint={'center_x': 0.5},
            bg_color=(0.20, 0.61, 0.56, 1),
            font_size='15sp'
        )
        self.btn_translate = RoundedButton(
            text='Translate',
            on_press=self.translate_text,
            size_hint=(1, None),
            height=dp(48),
            bg_color=(0.16, 0.50, 0.46, 1),
            font_size='15sp'
        )
        self.btn_listen = RoundedButton(
            text='Listen',
            on_press=self.speak_output_text,
            size_hint=(1, None),
            height=dp(48),
            bg_color=(0.37, 0.47, 0.74, 1),
            font_size='15sp'
        )
        self.btn_reset = RoundedButton(
            text='Clear',
            on_press=self.clear_boxes,
            size_hint=(1, None),
            height=dp(48),
            bg_color=(0.56, 0.64, 0.60, 1),
            font_size='15sp'
        )
        
        self.input_box = SoftTextInput(
            hint_text='Enter text to translate',
            size_hint=(1, None),
            height=dp(126),
            font_size='16sp',
            multiline=True
        )
        self.output_box = SoftTextInput(
            hint_text='Translation will appear here',
            readonly=True,
            size_hint=(1, None),
            height=dp(126),
            font_size='16sp',
            multiline=True
        )
        
        # Language select buttons
        self.input_button = RoundedButton(
            text='english',
            size_hint=(0.365, None),
            height=dp(46),
            bg_color=(0.22, 0.57, 0.52, 1),
            font_size='15sp',
            shorten=True,
            shorten_from='right'
        )
        self.input_button.bind(on_release=self.input_option.open)
        
        self.output_button = RoundedButton(
            text='hindi',
            size_hint=(0.365, None),
            height=dp(46),
            bg_color=(0.22, 0.57, 0.52, 1),
            font_size='15sp',
            shorten=True,
            shorten_from='right'
        )
        self.output_button.bind(on_release=self.output_option.open)

        # Create dropdown list choices
        for lang in values:
            input_btn = Button(
                text=lang,
                size_hint_y=None,
                height=dp(44),
                font_name=self.app_font_name,
                background_normal='',
                background_color=(0.93, 0.96, 0.94, 1),
                color=(0.15, 0.25, 0.22, 1),
                font_size='14sp'
            )
            input_btn.bind(on_release=lambda btn: self.update_button_text(self.input_button, btn.text))
            self.input_option.add_widget(input_btn)

            output_btn = Button(
                text=lang,
                size_hint_y=None,
                height=dp(44),
                font_name=self.app_font_name,
                background_normal='',
                background_color=(0.93, 0.96, 0.94, 1),
                color=(0.15, 0.25, 0.22, 1),
                font_size='14sp'
            )
            output_btn.bind(on_release=lambda btn: self.update_button_text(self.output_button, btn.text))
            self.output_option.add_widget(output_btn)

        # App layout
        self.scroll = ScrollView(
            do_scroll_x=False,
            do_scroll_y=True,
            bar_width=dp(3),
            scroll_type=['bars', 'content'],
            size_hint=(1, 1)
        )
        self.master = BoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            spacing=dp(12),
            padding=[dp(12), dp(16), dp(12), dp(16)]
        )

        header_card = CardBox(
            orientation='vertical',
            size_hint=(1, None),
            height=dp(104),
            padding=[dp(14), dp(10), dp(14), dp(10)],
            spacing=dp(2)
        )
        header_card.add_widget(self.title)
        header_card.add_widget(self.subtitle)

        lang_row = BoxLayout(size_hint=(1, None), height=dp(46), spacing=dp(8))
        lang_row.add_widget(self.input_button)
        lang_row.add_widget(self.btn_reverse)
        lang_row.add_widget(self.output_button)

        action_row = BoxLayout(size_hint=(1, None), height=dp(48), spacing=dp(8))
        action_row.add_widget(self.btn_translate)
        action_row.add_widget(self.btn_listen)
        action_row.add_widget(self.btn_reset)

        input_title = Label(
            text='Source Text',
            size_hint=(1, None),
            height=dp(26),
            color=(0.16, 0.28, 0.25, 1),
            bold=True,
            halign='left',
            valign='middle',
            font_name=self.app_font_name
        )
        input_title.bind(size=self._sync_label_text_size)

        output_title = Label(
            text='Translation',
            size_hint=(1, None),
            height=dp(26),
            color=(0.16, 0.28, 0.25, 1),
            bold=True,
            halign='left',
            valign='middle',
            font_name=self.app_font_name
        )
        output_title.bind(size=self._sync_label_text_size)

        self.master.add_widget(header_card)
        self.master.add_widget(lang_row)
        self.master.add_widget(input_title)
        self.master.add_widget(self.input_box)
        self.master.add_widget(action_row)
        self.master.add_widget(output_title)
        self.master.add_widget(self.output_box)
        self.master.add_widget(Widget(size_hint_y=1))

        self.master.bind(minimum_height=self._resize_master)
        self.scroll.bind(height=self._resize_master)
        self.scroll.add_widget(self.master)
        self.add_widget(self.scroll)
        Clock.schedule_once(self._resize_master, 0)
    
        

    def update_button_text(self, button, text):
        button.text = text
        self.input_option.dismiss()
        self.output_option.dismiss()

    def _sync_label_text_size(self, label, *_args):
        label.text_size = label.size

    def _resize_master(self, *_args):
        content_height = self.master.minimum_height
        viewport_height = self.scroll.height if self.scroll else 0
        self.master.height = max(content_height, viewport_height)
        self.scroll.scroll_y = 1

    def get_language_code(self, language_name):
        for code, name in LANGUAGES.items():
            if name == language_name:
                return code
        return None


    # By including the instance=None parameter, the methods become more versatile. They can be called without relying on an instance, making them suitable for various scenarios, such as static method calls or function references.
    def translate_text(self, instance=None):
        source_lang = self.get_language_code(self.input_button.text)
        target_lang = self.get_language_code(self.output_button.text)
        text = self.input_box.text.strip()

        try:
            if not target_lang:
                self.output_box.text = "Select an output language."
                return

            if not text:
                self.output_box.text = "Enter text to translate."
                return

            translator = Translator()
            translate_kwargs = {"dest": target_lang}
            if source_lang:
                translate_kwargs["src"] = source_lang

            translation_result = translator.translate(text, **translate_kwargs)
            if asyncio.iscoroutine(translation_result):
                translation_result = asyncio.run(translation_result)

            translated_text = translation_result.text
            self.output_box.text = translated_text
        except Exception as e:
            print(f"Translation error: {e}")
            self.output_box.text = f"Translation failed: {e}"

    def speak_output_text(self, instance=None):
        text_to_speak = self.output_box.text.strip() or self.input_box.text.strip()
        if not text_to_speak:
            self.output_box.text = "Nothing to speak. Translate or enter text first."
            return

        target_lang = self.get_language_code(self.output_button.text) or "en"
        Thread(target=self._tts_worker, args=(text_to_speak, target_lang), daemon=True).start()

    def _tts_worker(self, text_to_speak, target_lang):
        try:
            from gtts import gTTS
        except Exception:
            Clock.schedule_once(
                lambda dt: setattr(
                    self.output_box,
                    "text",
                    "TTS unavailable. Install gTTS: pip install gTTS"
                ),
                0
            )
            return

        try:
            with NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
                temp_path = temp_audio.name

            try:
                tts = gTTS(text=text_to_speak, lang=target_lang)
            except Exception:
                # Fallback when language code is unsupported by gTTS.
                tts = gTTS(text=text_to_speak, lang="en")

            tts.save(temp_path)
            Clock.schedule_once(lambda dt: self._play_tts_audio(temp_path), 0)
        except Exception as e:
            Clock.schedule_once(
                lambda dt: setattr(self.output_box, "text", f"TTS error: {e}"),
                0
            )

    def _play_tts_audio(self, audio_path):
        if self.tts_sound:
            self.tts_sound.stop()

        self._cleanup_temp_audio()
        self._tts_temp_path = audio_path
        self.tts_sound = SoundLoader.load(audio_path)

        if not self.tts_sound:
            self.output_box.text = (
                "Could not play TTS audio. Install ffpyplayer: "
                "pip install ffpyplayer"
            )
            self._cleanup_temp_audio()
            return

        self.tts_sound.bind(on_stop=lambda *_: self._cleanup_temp_audio())
        self.tts_sound.play()
    

    def clear_boxes(self, instance=None):
        self.input_box.text = ''
        self.output_box.text = ''

    def _cleanup_temp_audio(self):
        if self._tts_temp_path:
            try:
                Path(self._tts_temp_path).unlink(missing_ok=True)
            except Exception:
                pass
            self._tts_temp_path = None
        
    def reverse_text(self, instance=None):
        input_text = self.input_box.text
        output_text = self.output_box.text

        self.input_box.text = output_text
        self.output_box.text = input_text

        input_lang = self.input_button.text
        output_lang = self.output_button.text

        self.input_button.text = output_lang
        self.output_button.text = input_lang
 



class MainApp(App):
    app_font_name = StringProperty("Roboto")

    def build(self):
        Window.softinput_mode = "resize"
        self.app_font_name = register_app_font()
        sm = ScreenManager()
        sm.add_widget(MainScr(name="main", app_font_name=self.app_font_name))
        sm.add_widget(Home(name='home', app_font_name=self.app_font_name))
        return sm

if __name__ == '__main__':
    Builder.load_file(str(Path(__file__).with_name('main.kv')))
    MainApp().run()
