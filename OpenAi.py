import wikipedia
import pyttsx3
import threading
import time

from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView
from kivy.core.window import Window
from kivy.clock import Clock, mainthread

# Set window size for desktop
Window.size = (500, 700)

# Initialize TTS
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)

def speak(text):
    engine.say(text)
    engine.runAndWait()

class WikipediaBox(MDBoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=20, **kwargs)

        self.question_input = MDTextField(
            hint_text="Type your question here",
            size_hint_x=1,
            pos_hint={"center_x": 0.5},
            mode="rectangle"
        )
        self.add_widget(self.question_input)

        self.search_button = MDRaisedButton(
            text="Search Wikipedia",
            size_hint_x=1,
            pos_hint={"center_x": 0.5}
        )
        self.search_button.bind(on_release=self.on_search)
        self.add_widget(self.search_button)

        self.scroll = MDScrollView()
        self.result_label = MDLabel(
            text="",
            size_hint_y=None,
            halign="left",
            theme_text_color="Primary"
        )
        self.result_label.bind(texture_size=self.update_label_height)
        self.result_label.text_size = (Window.width - 60, None)
        self.scroll.add_widget(self.result_label)

        self.add_widget(self.scroll)

    def update_label_height(self, instance, size):
        instance.height = size[1]

    def on_search(self, instance):
        query = self.question_input.text.strip().lower()
        if not query:
            self.result_label.text = "[color=#ff0000]Please type a question.[/color]"
            return

        # Determine answer
        if "who is balaji" in query:
            answer = "HE IS MY GOD."
        elif "who is god" in query:
            answer = "According to me, who created me is god. So my god is BALAJI."
        else:
            try:
                wikipedia.set_lang("en")
                answer = wikipedia.summary(query, sentences=5)
            except wikipedia.DisambiguationError as e:
                answer = f"Too many results. Try: {', '.join(e.options[:3])}"
            except wikipedia.PageError:
                answer = "No page found for that topic."
            except Exception as e:
                answer = f"Error: {str(e)}"

        # Start speaking and typing
        threading.Thread(target=self.type_and_speak, args=(answer,)).start()

    def type_and_speak(self, text):
        # Start speaking in one thread
        threading.Thread(target=speak, args=(text,)).start()

        # Type out character by character
        typed = ""
        for char in text:
            typed += char
            Clock.schedule_once(lambda dt, t=typed: self.update_label(t))
            time.sleep(0.03)  # Typing speed

    @mainthread
    def update_label(self, text):
        self.result_label.text = text

class WikipediaApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Indigo"
        self.theme_cls.theme_style = "Light"
        return WikipediaBox()

if __name__ == "__main__":
    WikipediaApp().run()
