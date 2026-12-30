"""One page in a window of its own: page.py NAME ADDRESS PICTURE. It remembers nothing."""
import subprocess
import sys
from pathlib import Path
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor, QFontDatabase
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEnginePermission, QWebEngineProfile, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QMessageBox
name, url, art = (sys.argv + ['', '', ''])[1:4]; OURS = ('https://invariancetech.info/', 'http://127.0.0.1:7070/')
GROUND, INK, LIT = {'head': ('#e9dfca', '#0b0806', '#ff3d14'), 'face': ('#ff3d14', '#0b0806', '#f6ecd8'), 'moon': ('#0b0806', '#ff3d14', '#f6ecd8')}.get(art, ('#0b0806', '#f6ecd8', '#ff3d14'))
LOST = f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:O;src:url(http://127.0.0.1:7070/assets/fonts/InvarianceOrbit.woff2)}}body{{margin:0;height:100vh;background:{GROUND};color:{INK};font:20px/1.5 "Invariance Text",sans-serif;display:flex;flex-direction:column;justify-content:flex-end;padding:0 0 9vh 6vh;box-sizing:border-box}}h1{{font:700 min(19vh,13vw)/.9 O;margin:0 0 4vh}}p{{max-width:34em;margin:0 0 1em}}a{{color:{LIT}}}</style><h1>No line</h1><p>{name} needs the internet and there isn’t any, or the site can’t be reached from this network. Press the words at the top right to choose a network, then <a href="{url}">try again</a>.<p>Read, Plan, Play and Write all work without it.'''


class Page(QWebEnginePage):
    def acceptNavigationRequest(self, u, kind, main):
        t = u.toString()
        if main and kind == QWebEnginePage.NavigationType.NavigationTypeLinkClicked and not t.startswith(OURS) and u.scheme() in ('http', 'https'): away(t); return False
        return True
    def javaScriptConsoleMessage(self, *a): '--talk' in sys.argv and print(*a, file=sys.stderr)


def away(t): subprocess.Popen(['/opt/sovnet/sovnet', t], start_new_session=True)


app = QApplication(sys.argv)
for f in (Path(__file__).resolve().parent / 'fonts').glob('*.ttf'): QFontDatabase.addApplicationFont(str(f))
prof = QWebEngineProfile(app); v = QWebEngineView(); p = Page(prof, v); v.setPage(p); v.setWindowTitle(name); p.setBackgroundColor(QColor(GROUND)); s = p.settings(); s.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True); s.setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, True)
v.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)


def full(r): r.accept(); v.showFullScreen() if r.toggleOn() else v.showMaximized()


def ended(ok):
    if not ok and p.url().toString().startswith(('http', 'chrome-error', '')) and not getattr(p, 'lost', 0): p.lost = 1; p.setHtml(LOST, QUrl('http://127.0.0.1:7070/'))
    else: p.lost = 0


def allow(q):
    t = q.permissionType(); P = QWebEnginePermission.PermissionType; w = {P.MediaAudioCapture: 'the microphone', P.MediaVideoCapture: 'the camera', P.MediaAudioVideoCapture: 'the microphone and camera', P.ClipboardReadWrite: 'what you’ve copied'}.get(t)
    ok = w and q.origin().toString().startswith(OURS) and QMessageBox.question(v, name, f'Let {name} use {w}?') == QMessageBox.StandardButton.Yes; q.grant() if ok else q.deny()


def fetch(d): d.setDownloadDirectory(str(Path.home() / 'Downloads')); d.accept()


p.fullScreenRequested.connect(full); p.loadFinished.connect(ended); p.permissionRequested.connect(allow); p.newWindowRequested.connect(lambda r: away(r.requestedUrl().toString())); prof.downloadRequested.connect(fetch); v.load(QUrl(url)); v.showMaximized(); sys.exit(app.exec())
