import os
import sys # <-- AJOUT IMPORTANT
import subprocess
import threading
import re
import webbrowser
from functools import partial

# --- Kivy Imports ---
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.properties import StringProperty # <-- AJOUT IMPORTANT

# --- FONCTION HELPER POUR PYINSTALLER ---
# Cette fonction trouve le chemin correct pour nos fichiers (logo, etc.)
def resource_path(relative_path):
    """ Obtenir le chemin absolu de la ressource, fonctionne pour le dev et pour PyInstaller """
    try:
        # PyInstaller crée un dossier temporaire et stocke le chemin dans _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- DESIGN PROFESSIONNEL ---
KV = """
#:kivy 2.1.0

#:set color_primary (0.2, 0.55, 1, 1)
#:set color_secondary (0.1, 0.35, 0.8, 1)
#:set color_background (0.08, 0.08, 0.1, 1)
#:set color_foreground (0.18, 0.18, 0.22, 1)
#:set color_text (0.9, 0.9, 0.9, 1)
#:set color_success (0.3, 1, 0.3, 1)
#:set color_error (1, 0.3, 0.3, 1)

<LinkButton@Button>:
    background_color: (0,0,0,0)
    color: color_primary
    size_hint_y: None
    height: 40
    halign: 'center'
    underline: True

<AboutPopup@Popup>:
    title: "À Propos de Jessna Downloader"
    title_align: 'center'
    title_font_name: 'seguiemj'
    separator_color: color_primary
    size_hint: 0.8, 0.8
    auto_dismiss: False

    BoxLayout:
        orientation: 'vertical'
        padding: 20
        spacing: 10

        Label:
            text: "Version 1.0"
            font_size: '14sp'
            color: (0.7, 0.7, 0.7, 1)
            size_hint_y: None
            height: 20
        
        Widget:
            size_hint_y: None
            height: 15
            
        Label:
            text: "Cette application permet de télécharger des vidéos et de la musique depuis diverses plateformes."
            font_size: '16sp'
            text_size: self.width, None
            halign: 'center'
            padding: [0, 10]

        Widget:
            size_hint_y: None
            height: 15

        Label:
            text: "Créé avec ❤️ par Jessna TechLearn"
            font_name: 'seguiemj'
            font_size: '16sp'
            size_hint_y: None
            height: 40
        
        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: self.minimum_height
            padding: [0, 10, 0, 10]

            Label:
                text: "Chadrack Mbu Jess"
                bold: True
                font_size: '18sp'
                size_hint_y: None
                height: 30
            Label:
                text: "Fondateur & Directeur Général"
                italic: True
                size_hint_y: None
                height: 25
            Label:
                text: "Représentant légal de Jessna TechLearn"
                font_size: '14sp'
                color: (0.7, 0.7, 0.7, 1)
                size_hint_y: None
                height: 20

        Label:
            text: "Pour plus d'informations, contactez-nous :"
            size_hint_y: None
            height: 30
        
        LinkButton:
            text: "Email: jessnatechlearn@gmail.com"
            on_press: app.open_link("mailto:jessnatechlearn@gmail.com")
        
        Label:
            text: "Contact: +243 891 433 419"
            size_hint_y: None
            height: 30
        
        LinkButton:
            text: "Site Web"
            on_press: app.open_link("https://jessnatechlearn.com")
        
        LinkButton:
            text: "Cours en Ligne"
            on_press: app.open_link("https://techlearnjess.pythonanywhere.com")

        Widget: # Spacer

        Button:
            text: "Fermer"
            size_hint_y: None
            height: 50
            on_press: root.dismiss()


<DownloaderLayout>:
    canvas.before:
        Color:
            rgba: color_background
        Rectangle:
            pos: self.pos
            size: self.size

    orientation: 'vertical'
    padding: [40, 20, 40, 20]
    spacing: 15

    BoxLayout:
        size_hint_y: None
        height: 25
        Button:
            text: "ℹ️ À Propos"
            font_name: 'seguiemj'
            font_size: '15sp'
            size_hint_x: None
            width: 110
            pos_hint: {'right': 1}
            background_color: (0,0,0,0)
            color: (0.7, 0.7, 0.7, 1)
            on_press: root.open_about_popup()

    Label:
        text: "Jessna Downloader"
        font_size: '32sp'
        bold: True
        color: color_primary
        size_hint_y: None
        height: 40

    Image:
        # --- MODIFICATION DE LA SOURCE ---
        source: root.logo_source
        size_hint: (None, None)
        size: (120, 120)
        allow_stretch: True
        pos_hint: {'center_x': 0.5}
        padding: [0, 10, 0, 10]

    TextInput:
        id: url_input
        hint_text: "🎬  Collez une URL ici"
        font_name: 'seguiemj'
        multiline: False
        font_size: '18sp'
        size_hint_y: None
        height: 55
        background_color: color_foreground
        foreground_color: color_text
        padding: [15, 15, 15, 15]
        cursor_color: color_primary
        border: (0, 0, 0, 0)
        on_text_validate: root.start_download_thread()

    Button:
        id: download_button
        text: "⬇️  Télécharger"
        font_name: 'seguiemj'
        font_size: '20sp'
        size_hint_y: None
        height: 60
        bold: True
        color: (1, 1, 1, 1)
        background_color: (0, 0, 0, 0)
        disabled: not url_input.text
        on_press: root.start_download_thread()
        canvas.before:
            Color:
                rgba: color_primary if self.state == 'normal' else color_secondary
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [18,]

    BoxLayout:
        id: progress_layout
        size_hint_y: None
        height: 40
        opacity: 0
        spacing: 12

        ProgressBar:
            id: progress_bar
            max: 100
            value: 0
            size_hint_y: None
            height: 15
            pos_hint: {'center_y': 0.5}

        Label:
            id: progress_label
            text: "0%"
            size_hint_x: 0.2
            font_size: '16sp'
            color: color_text
    
    Widget:

    LinkButton:
        text: "Powered by Jessna TechLearn"
        font_size: '12sp'
        color: (0.6, 0.6, 0.6, 1)
        underline: False
        on_press: app.open_link("https://jessnatechlearn.com")

    Label:
        id: status_label
        text: "Prêt à télécharger."
        font_name: 'seguiemj'
        font_size: '16sp'
        color: (0.7, 0.7, 0.7, 1)
        halign: 'center'
        text_size: self.width, None
        size_hint_y: None
        height: self.texture_size[1]
"""

class AboutPopup(Popup):
    pass

class DownloaderLayout(BoxLayout):
    # --- AJOUT DE LA PROPRIÉTÉ POUR LE LOGO ---
    logo_source = StringProperty(resource_path('logo_jessna.png'))

    def open_about_popup(self):
        popup = AboutPopup()
        popup.open()

    def start_download_thread(self):
        url = self.ids.url_input.text.strip()
        if not url: return

        self.ids.download_button.disabled = True
        self.ids.download_button.text = "⏳ Préparation..."

        Animation(opacity=1, duration=0.3).start(self.ids.progress_layout)
        self.ids.progress_bar.value = 0
        self.ids.progress_label.text = "0%"

        thread = threading.Thread(target=self.run_download, args=(url,))
        thread.start()

    def run_download(self, url):
        download_folder = 'downloads'
        cookies_file = 'cookies.txt'
        if not os.path.exists(download_folder): os.makedirs(download_folder)

        if not os.path.exists(resource_path(cookies_file)):
            self.schedule_ui_update(False, f"❌ Fichier '{cookies_file}' introuvable.\nCe fichier est nécessaire pour l'authentification.")
            return

        try:
            Clock.schedule_once(lambda dt: self.set_status("Recherche du titre...", (0.7, 0.7, 0.7, 1)))
            title_command = ['yt-dlp', '--get-title', '--no-playlist', '--cookies', resource_path(cookies_file), url]
            title_process = subprocess.run(title_command, capture_output=True, text=True, check=True, encoding='utf-8')
            title = title_process.stdout.strip()

            Clock.schedule_once(lambda dt: self.set_status(f"Téléchargement de :\n{title}", (0.7, 0.7, 0.7, 1)))
            self.ids.download_button.text = "⏳ Téléchargement..."

            dl_command = ['yt-dlp', '--progress', '--newline', '--cookies', resource_path(cookies_file), '--no-playlist', '-P', download_folder, '-o', '%(title)s.%(ext)s', '--merge-output-format', 'mp4', '-f', 'bv*[vcodec^=avc1]+ba[acodec^=mp4a]/b[ext=mp4]/best', url]
            
            process = subprocess.Popen(dl_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='ignore', bufsize=1)
            
            progress_regex = re.compile(r"\[download\]\s+([0-9.]+)%")
            for line in iter(process.stdout.readline, ''):
                if match := progress_regex.search(line):
                    Clock.schedule_once(partial(self.update_progress, float(match.group(1))))
            
            process.wait()
            if process.returncode == 0:
                Clock.schedule_once(partial(self.update_progress, 100))
                self.schedule_ui_update(True, "✅ Téléchargement terminé !")
            else:
                error_output = process.stderr.read()
                if "sign in" in error_output.lower() or "login_required" in error_output.lower():
                    self.schedule_ui_update(False, "❌ Authentification échouée.\nVos cookies sont invalides ou expirés.\nVeuillez recréer le fichier cookies.txt.")
                else:
                    self.schedule_ui_update(False, f"Erreur: {error_output.strip().splitlines()[-1]}")

        except subprocess.CalledProcessError:
            self.schedule_ui_update(False, "❌ Impossible de trouver la vidéo.\nVérifiez l'URL ou vos cookies.")
        except Exception as e:
            self.schedule_ui_update(False, f"Erreur inattendue: {e}")

    def schedule_ui_update(self, success, message):
        Clock.schedule_once(partial(self.update_ui_after_download, success, message))

    def set_status(self, text, color, *args):
        self.ids.status_label.text = text
        self.ids.status_label.color = color

    def update_progress(self, percentage, *args):
        Animation.cancel_all(self.ids.progress_bar)
        Animation(value=percentage, duration=0.25).start(self.ids.progress_bar)
        self.ids.progress_label.text = f"{int(percentage)}%"

    def update_ui_after_download(self, success, message, *args):
        self.set_status(message, (0.3, 1, 0.3, 1) if success else (1, 0.3, 0.3, 1))
        if success:
            self.ids.url_input.text = ""

        def hide_progress(*args):
            Animation(opacity=0, duration=0.3).start(self.ids.progress_layout)

        Clock.schedule_once(hide_progress, 3)

        self.ids.download_button.disabled = False
        self.ids.download_button.text = "⬇️  Télécharger"

class JessnaApp(App):
    def build(self):
        self.title = "Jessna Downloader"
        self.icon = resource_path('logo_jessna.png') # Utilisation du helper pour l'icône
        Builder.load_string(KV)
        return DownloaderLayout()

    def open_link(self, url):
        webbrowser.open(url)

if __name__ == '__main__':
    JessnaApp().run()
