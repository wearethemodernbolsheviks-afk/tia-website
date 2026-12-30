"""The desk of Sovnet OS: one picture, ten words, and a line along the top. The picture has a stroke for each megabyte of memory in the machine, and the ones in use are in the third colour."""
import ctypes as C
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from PySide6.QtCore import QEvent, QPoint, QPointF, QProcess, QRect, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontDatabase, QFontMetricsF, QIcon, QImage, QPainter, QPainterPath, QPalette, QPen, QPolygonF, QTextCursor, QTextOption
from PySide6.QtWidgets import QApplication, QFrame, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMenu, QPlainTextEdit, QPushButton, QScrollArea, QSlider, QVBoxLayout, QHBoxLayout, QWidget, QSizePolicy

HERE = Path(__file__).resolve().parent; RUN = Path('/run/sovnet'); HOME = Path.home(); LIB = C.CDLL(str(HERE / 'libstrokes.so')); LIB.field.restype = C.c_void_p
SITE, NEAR = 'https://invariancetech.info', 'http://127.0.0.1:7070'
ART = {'head': (0xffe9dfca, 0xff0b0806, 0xffff3d14), 'face': (0xffff3d14, 0xff0b0806, 0xfff6ecd8), 'moon': (0xff0b0806, 0xffff3d14, 0xfff6ecd8), 'two': (0xff0b0806, 0xfff6ecd8, 0xffff3d14)}
BLACK, CREAM, RED = '#0b0806', '#f6ecd8', '#ff3d14'
WORDS = [
    ('Browse', 'Sovnet, our own browser, with everything it needs already here.'),
    ('Read', '121 books and pamphlets, all on the stick. You don’t need a connection.'),
    ('Plan', 'The whole world’s work in one table. Share it out again and see what’s left.'),
    ('Play', 'Lights Out, a long game about the dark. It’s on the stick too.'),
    ('Write', 'A sheet of paper. It’s gone when you switch off, unless you keep it.'),
    ('Keep', 'Copy what you’ve written or downloaded to another stick.'),
    ('Talk', 'Council rooms, for people who have the same key. Needs a connection.'),
    ('Ask', 'Pluribus, which answers out of the archive. Needs a connection, and a few hundred megabytes of memory or more.'),
    ('Set', 'The internet, sound, keyboard, clock and picture.'),
    ('Off', 'Everything’s wiped and the machine stops.')]


def read(p, other=''):
    try: return Path(p).read_text().strip()
    except (OSError, ValueError): return other


def run(*a, wait=8):
    try: r = subprocess.run(a, capture_output=True, text=True, timeout=wait); return r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.TimeoutExpired) as e: return 1, '', str(e)


def start(*a): subprocess.Popen(a, start_new_session=True, stdin=subprocess.DEVNULL)


def memory():
    m = dict(re.findall(r'^(\w+):\s+(\d+)', read('/proc/meminfo'), re.M)); t = int(m.get('MemTotal', 4 << 20)); return t // 1024, (t - int(m.get('MemAvailable', t // 2))) // 1024


def orbit(px, w=700): f = QFont('Invariance Orbit'); f.setPixelSize(max(8, int(px))); f.setWeight(QFont.Weight(w)); return f


def text(px, w=400): f = QFont('Invariance Text'); f.setPixelSize(max(8, int(px))); f.setWeight(QFont.Weight(w)); return f


class Look:
    """the picture and its three colours"""
    def __init__(self): n = read(RUN / 'art'); self.name = n if n in ART else 'head'
    ground = property(lambda s: QColor.fromRgba(ART[s.name][0])); ink = property(lambda s: QColor.fromRgba(ART[s.name][1])); lit = property(lambda s: QColor.fromRgba(ART[s.name][2]))


class Desk(QWidget):
    def __init__(self, os_):
        super().__init__(None, Qt.WindowType.FramelessWindowHint); self.os = os_; self.setAttribute(Qt.WidgetAttribute.WA_X11NetWmWindowTypeDesktop); self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent); self.setMouseTracking(True); self.setWindowTitle('desk')
        self.field = self.im = None; self.at = -1; self.mouse = None; self.asking = False; self.fall = 0.; self.total, self.used = memory(); self.awake = int(read(RUN / 'awake', '0') or 0); self.boxes = []; self.spot = None
        self.clock = QTimer(self); self.clock.timeout.connect(self.tick); self.clock.start(2000); self.rise = QTimer(self); self.rise.timeout.connect(self.wake); self.rise.start(40)
        self.magnet = QTimer(self); self.magnet.setSingleShot(True); self.magnet.setInterval(16); self.magnet.timeout.connect(self.pulled)

    def words(self): return [('Off', 'Yes. Wipe it and stop.'), ('Again', 'Wipe it and start from the beginning.'), ('Stay', 'Go back.')] if self.asking else WORDS

    def size(self): r = self.devicePixelRatioF(); return int(round(self.width() * r)), int(round(self.height() * r))

    def cut(self):
        w, h = self.size(); m = (HERE / 'art' / f'{self.os.look.name}.map').read_bytes(); self.field and LIB.let_go(C.c_void_p(self.field)); self.field = LIB.field(w, h, self.total, m, 7); self.im = QImage(w, h, QImage.Format.Format_RGB32); self.draw(QRect(0, 0, w, h))

    def resizeEvent(self, e): self.cut()

    def draw(self, r, mouse=None):
        w, h = self.size(); r = r.intersected(QRect(0, 0, w, h)); g, i, l = ART[self.os.look.name]; x, y = mouse or (-1, -1)
        LIB.draw(C.c_void_p(self.field), C.c_void_p(C.addressof(C.c_char.from_buffer(self.im.bits()))), self.im.bytesPerLine() // 4, r.x(), r.y(), r.right() + 1, r.bottom() + 1,
                 C.c_uint32(g), C.c_uint32(i), C.c_uint32(l), self.awake, self.used, C.c_float(self.fall), C.c_float(x), C.c_float(y), C.c_float(1))

    def wake(self):
        if self.awake >= 1000: self.rise.stop(); return
        self.awake = min(1000, self.awake + max(6, (1000 - self.awake) // 14)); self.again()

    def again(self): (self.field and (self.draw(self.im.rect(), self.spot), self.update()))

    def tick(self):
        if self.os.busy(): return
        t, u = memory()
        if abs(u - self.used) > 3: self.used = u; self.again()

    def pulled(self):
        """strokes near the pointer turn to it, like filings to a magnet"""
        if not self.field or self.fall: return
        r = self.devicePixelRatioF(); R = int(self.size()[1] * .17) + 40; new = (self.mouse.x() * r, self.mouse.y() * r) if self.mouse else None; box = QRect()
        for p in (self.spot, new):
            if p: box = box.united(QRect(int(p[0]) - R, int(p[1]) - R, 2 * R, 2 * R))
        self.spot = new; self.draw(box, new); self.update(QRect(int(box.x() / r) - 2, int(box.y() / r) - 2, int(box.width() / r) + 4, int(box.height() / r) + 4))

    def paintEvent(self, e):
        p = QPainter(self); r = self.devicePixelRatioF(); q = e.rect(); p.drawImage(QRectF(q), self.im, QRectF(q.x() * r, q.y() * r, q.width() * r, q.height() * r))
        if self.fall or self.awake < 300: return
        p.setRenderHint(QPainter.RenderHint.Antialiasing); H = self.height(); L = self.words(); big = H * (.115 if self.asking else .0575); f = orbit(big * .92); fm = QFontMetricsF(f); x = H * .055; y = H - H * .06 - big * 1.12 * (len(L) - 1); self.boxes = []; look = self.os.look
        for i, (word, about) in enumerate(L):
            path = QPainterPath(); path.addText(QPointF(x, y), f, word); p.setPen(QPen(look.ground, big * .42, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)); p.setBrush(look.ground); p.drawPath(path)
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(look.lit if i == self.at else look.ink); p.drawPath(path); w = fm.horizontalAdvance(word); self.boxes.append(QRectF(x - 14, y - big * .92, max(w, H * .22) + 28, big * 1.12))
            if i == self.at: self.small(p, x + w + big * .55, y - big * .02, about, H * .0185, H * .44)
            y += big * 1.12
        if not self.asking: a = f'{self.total - self.used:,} of {self.total:,} megabytes free'; self.small(p, x, H * .115, a, H * .024, H, 600); self.small(p, x, H * .115 + H * .03, 'There’s a stroke here for every megabyte of memory in this computer. The coloured ones are in use.', H * .0165, H * .44)

    def small(self, p, x, y, t, px, wide, weight=450):
        f = text(px, weight); fm = QFontMetricsF(f); line, lines = '', []
        for w in t.split():
            if fm.horizontalAdvance(line + ' ' + w) > wide and line: lines.append(line); line = w
            else: line = (line + ' ' + w).strip()
        lines.append(line); y -= (len(lines) - 1) * px * 1.3 if x > self.height() * .1 else 0
        for l in lines:
            path = QPainterPath(); path.addText(QPointF(x, y), f, l); p.setPen(QPen(self.os.look.ground, px * 1.35, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)); p.setBrush(self.os.look.ground); p.drawPath(path); p.setPen(Qt.PenStyle.NoPen); p.setBrush(self.os.look.ink); p.drawPath(path); y += px * 1.3

    def hit(self, q): return next((i for i, b in enumerate(self.boxes) if b.contains(QPointF(q))), -1)

    def mouseMoveEvent(self, e):
        self.mouse = e.position(); i = self.hit(e.position())
        if i != self.at and (i >= 0 or not self.asking): self.at = i; self.setCursor(Qt.CursorShape.PointingHandCursor if i >= 0 else Qt.CursorShape.ArrowCursor); self.update()
        if not self.magnet.isActive(): self.magnet.start()

    def leaveEvent(self, e): self.mouse = None; self.pulled()

    def mousePressEvent(self, e): i = self.hit(e.position()); i >= 0 and self.do(self.words()[i][0])

    def keyPressEvent(self, e):
        n = len(self.words()); k = e.key()
        if k in (Qt.Key.Key_Down, Qt.Key.Key_Tab): self.at = (self.at + 1) % n
        elif k in (Qt.Key.Key_Up, Qt.Key.Key_Backtab): self.at = (self.at - 1) % n
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.at >= 0: self.do(self.words()[self.at][0]); return
        elif k == Qt.Key.Key_Escape: self.asking = False; self.at = -1
        elif e.text().strip():
            c = [i for i, w in enumerate(self.words()) if w[0].lower().startswith(e.text().lower())]
            if c: self.at = next((i for i in c if i > self.at), c[0])
        self.update()

    def do(self, w):
        if self.asking:
            if w == 'Stay': self.asking = False; self.at = -1; self.update()
            else: self.down('r' if w == 'Again' else 'o')
        elif w == 'Off': self.ask()
        else: self.os.open(w)

    def ask(self): self.asking = True; self.at = 2; self.update()

    def down(self, how):
        """the strokes fall, then sweep does the rest"""
        self.clock.stop(); self.os.band.hide(); self.raise_(); self.spot = None; t0 = time.time(); t = QTimer(self)
        def step():
            self.fall = min(1., .001 + (time.time() - t0) / 2.2); self.draw(self.im.rect()); self.update()
            if self.fall >= 1:
                t.stop()
                try: f = os.open(RUN / 'end', os.O_WRONLY | os.O_NONBLOCK); os.write(f, how.encode())
                except OSError: run('sudo', '-n', '/usr/bin/systemctl', 'reboot' if how == 'r' else 'poweroff')
        t.timeout.connect(step); t.start(30)


class Band(QWidget):
    """the line along the top: what's open, and the few things you want to know"""
    TALL = 34

    def __init__(self, os_):
        super().__init__(None, Qt.WindowType.FramelessWindowHint); self.os = os_; self.setAttribute(Qt.WidgetAttribute.WA_X11NetWmWindowTypeDock); self.setMouseTracking(True); self.setWindowTitle('band'); self.wins = []; self.active = ''; self.boxes = []; self.over = None; self.note = ''; self.state = {}
        self.t = QTimer(self); self.t.timeout.connect(self.look); self.t.start(6000); self.spy = QProcess(self); self.spy.readyReadStandardOutput.connect(self.windows); self.spy.start('xprop', ['-spy', '-root', '_NET_CLIENT_LIST', '_NET_ACTIVE_WINDOW']); QTimer.singleShot(300, self.look)

    def windows(self):
        o = bytes(self.spy.readAllStandardOutput().data()).decode(errors='replace'); a = re.findall(r'_NET_ACTIVE_WINDOW.*?# (0x[0-9a-f]+)', o)
        if a: self.active = f'{int(a[-1], 16):#010x}'
        self.names()

    def names(self):
        _, o, _ = run('wmctrl', '-l', wait=2); self.wins = []
        for l in o.splitlines():
            i, _, _, *t = l.split(None, 3); t = (t or [''])[0]
            if t in ('desk', 'band'): continue
            self.wins.append((i, t))
        self.update()

    def look(self):
        s = {}; p = Path('/sys/class/power_supply'); b = [x for x in (p.iterdir() if p.is_dir() else []) if read(x / 'type') == 'Battery' and read(x / 'scope') != 'Device']
        if b: s['battery'] = f"{read(b[0] / 'capacity')}%" + (' charging' if read(b[0] / 'status') == 'Charging' else '')
        _, o, _ = run('wpctl', 'get-volume', '@DEFAULT_AUDIO_SINK@', wait=2); m = re.search(r'([\d.]+)( \[MUTED\])?', o); s['sound'] = ('silent' if m[2] or float(m[1]) == 0 else f'sound {round(float(m[1]) * 100)}') if m else ''
        _, o, _ = run('nmcli', '-t', '-f', 'TYPE,STATE,CONNECTION', 'device', wait=3); c = [l.split(':', 2) for l in o.splitlines()]; c = [x for x in c if len(x) == 3 and x[1].startswith('connected') and x[0] in ('wifi', 'ethernet')]
        s['net'] = ('cable' if c[0][0] == 'ethernet' else c[0][2]) if c else 'not connected'; self.state = s; self.names()

    def say(self, t): self.note = t; self.update(); QTimer.singleShot(6000, lambda: (setattr(self, 'note', ''), self.update()))

    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing); l = self.os.look; dark = bool(self.os.busy()); g, k, h = (QColor(BLACK), QColor(CREAM), QColor(RED)) if dark else (l.ground, l.ink, l.lit); p.fillRect(self.rect(), g); self.boxes = []; x = 18.; y = 22.
        def word(t, f, what, x, right=False, on=False):
            fm = QFontMetricsF(f); w = fm.horizontalAdvance(t); x0 = x - w if right else x; p.setFont(f); p.setPen(h if on or self.over == what else k); p.drawText(QPointF(x0, y), t); self.boxes.append((QRectF(x0 - 8, 0, w + 16, self.TALL), what)); return x0 - 26 if right else x0 + w + 26
        r = self.width() - 18.; r = word(time.strftime('%H:%M'), text(14, 600), 'clock', r, True)
        for n in ('battery', 'sound', 'net'):
            if self.state.get(n): r = word(self.state[n][:28], text(14), n, r, True)
        x = word('Sovnet OS', orbit(13), 'desk', x) + 8
        if self.note: p.setFont(text(14, 600)); p.setPen(h); p.drawText(QPointF(x, y), self.note); return
        wide = max(60., (r - x) / max(1, len(self.wins)) - 60)
        for i, t in self.wins:
            f = text(14, 600 if i == self.active else 400); t = QFontMetricsF(f).elidedText(t, Qt.TextElideMode.ElideRight, min(wide, 260)); x = word(t, f, ('go', i), x, on=False) - 16
            if i == self.active: p.setPen(QPen(h, 2)); b = self.boxes[-1][0]; p.drawLine(QPointF(b.x() + 8, 30), QPointF(b.right() - 8, 30))
            p.setPen(QPen(h if self.over == ('shut', i) else k, 1.4)); p.drawLine(QPointF(x, 14), QPointF(x + 7, 21)); p.drawLine(QPointF(x + 7, 14), QPointF(x, 21)); self.boxes.append((QRectF(x - 6, 0, 20, self.TALL), ('shut', i))); x += 32

    def hit(self, q): return next((w for b, w in reversed(self.boxes) if b.contains(q)), None)
    def mouseMoveEvent(self, e): self.over = self.hit(e.position()); self.setCursor(Qt.CursorShape.PointingHandCursor if self.over else Qt.CursorShape.ArrowCursor); self.update()
    def leaveEvent(self, e): self.over = None; self.update()

    def mousePressEvent(self, e):
        w = self.hit(e.position())
        if w == 'desk': self.os.desk_now()
        elif w in ('net', 'battery', 'clock'): self.os.open('Set')
        elif w == 'sound': run('wpctl', 'set-mute', '@DEFAULT_AUDIO_SINK@', 'toggle'); self.look()
        elif w: run('wmctrl', '-i', '-a' if w[0] == 'go' else '-c', w[1])

    def wheelEvent(self, e):
        if self.hit(e.position()) == 'sound': run('wpctl', 'set-volume', '-l', '1', '@DEFAULT_AUDIO_SINK@', '5%+' if e.angleDelta().y() > 0 else '5%-'); self.look()


def sheet(ground, ink, lit): return f'''
* {{ font-family: "Invariance Text"; font-size: 17px; color: {ink}; }} QWidget#sheet, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {ground}; border: 0; }} QPlainTextEdit > QWidget {{ background: {ground}; }} QLabel#big {{ font-family: "Invariance Orbit"; font-weight: 700; font-size: 78px; }} QLabel#mid {{ font-family: "Invariance Orbit"; font-weight: 700; font-size: 22px; }}
QPushButton {{ background: transparent; border: 0; border-bottom: 2px solid {ink}; padding: 5px 1px; text-align: left; font-weight: 600; }} QPushButton:hover, QPushButton:focus {{ color: {lit}; border-color: {lit}; }} QPushButton:disabled {{ border-color: transparent; }} QPushButton[on="1"] {{ color: {lit}; border-color: {lit}; }}
QLineEdit {{ background: transparent; border: 0; border-bottom: 2px solid {ink}; padding: 5px 1px; selection-background-color: {lit}; }} QPlainTextEdit {{ background: {ground}; border: 0; selection-background-color: {lit}; selection-color: {ground}; }} QListWidget {{ background: transparent; border: 0; outline: 0; }} QListWidget::item {{ padding: 7px 0; }} QListWidget::item:selected, QListWidget::item:hover {{ color: {lit}; background: transparent; }}
QSlider::groove:horizontal {{ height: 2px; background: {ink}; }} QSlider::handle:horizontal {{ width: 6px; height: 26px; margin: -12px 0; background: {lit}; }} QScrollBar:vertical {{ background: transparent; width: 9px; }} QScrollBar::handle:vertical {{ background: {ink}; min-height: 40px; }} QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ background: none; height: 0; }}'''


class Sheet(QWidget):
    """a window of our own: a wide sheet of paper in the picture's colours"""
    def __init__(self, os_, name): super().__init__(); self.os = os_; self.setObjectName('sheet'); self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground); self.setWindowTitle(name); self.paint_(); self.resize(1200, 800)
    def paint_(self): l = self.os.look; self.setStyleSheet(sheet(l.ground.name(), l.ink.name(), l.lit.name()))
    def marks_in(self, n, total, clear=None):
        """the same picture behind the sheet, made of as many strokes as there are things on it"""
        k = (self.width(), self.height(), n, total, self.os.look.name)
        if getattr(self, 'cut_', None) != k:
            r = self.devicePixelRatioF(); w, h = int(self.width() * r), int(self.height() * r); f = LIB.field(w, h, total, (HERE / 'art' / f'{self.os.look.name}.map').read_bytes(), 7); im = QImage(w, h, QImage.Format.Format_RGB32); g, i, _ = ART[self.os.look.name]
            LIB.draw(C.c_void_p(f), C.c_void_p(C.addressof(C.c_char.from_buffer(im.bits()))), im.bytesPerLine() // 4, 0, 0, w, h, C.c_uint32(g), C.c_uint32(i), C.c_uint32(i), min(1000, 1 + n * 1000 // total) if n else 0, 0, C.c_float(0), C.c_float(-1), C.c_float(-1), C.c_float(0)); LIB.let_go(C.c_void_p(f)); self.cut_ = k; self.back = im
        p = QPainter(self); p.drawImage(QRectF(self.rect()), self.back, QRectF(self.back.rect())); clear and p.fillRect(clear, self.os.look.ground)

    def label(self, t, name=''): w = QLabel(t); w.setObjectName(name); w.setWordWrap(True); w.setTextFormat(Qt.TextFormat.PlainText); return w
    def button(self, t, f): b = QPushButton(t); b.clicked.connect(lambda: f()); b.setCursor(Qt.CursorShape.PointingHandCursor); b.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed); return b
    def row(self, *w):
        h = QHBoxLayout(); h.setSpacing(30); h.setContentsMargins(0, 6, 0, 10)
        for x in w: h.addWidget(x)
        h.addStretch(1); return h


class Set(Sheet):
    BOARDS = [('English, US', 'us'), ('English, UK', 'gb'), ('Русская', 'us,ru'), ('Українська', 'us,ua'), ('Deutsch', 'de'), ('Français', 'fr'), ('Español', 'es'), ('Español, Latinoamérica', 'latam'), ('Português, Brasil', 'br'), ('Italiano', 'it'), ('Türkçe', 'tr'), ('Polski', 'pl'), ('Ελληνικά', 'us,gr'), ('العربية', 'us,ara'), ('فارسی', 'us,ir'), ('हिन्दी', 'us,in'), ('Čeština', 'cz'), ('Svenska', 'se'), ('Srpski', 'us,rs')]

    def __init__(self, os_):
        super().__init__(os_, 'Set'); a = QScrollArea(); a.setWidgetResizable(True); inner = QWidget(); a.setWidget(inner); out = QVBoxLayout(self); out.setContentsMargins(0, 0, 0, 0); out.addWidget(a); all_ = QHBoxLayout(inner); all_.setContentsMargins(60, 40, 60, 40); all_.setSpacing(70); left, right = QVBoxLayout(), QVBoxLayout(); [x.setSpacing(14) for x in (left, right)]; all_.addLayout(left, 5); all_.addLayout(right, 4)
        left.addWidget(self.label('Internet', 'big')); self.now = self.label(''); left.addWidget(self.now); self.nets = QListWidget(); self.nets.setMinimumHeight(330); self.nets.itemActivated.connect(self.pick); self.nets.itemClicked.connect(self.pick); left.addWidget(self.nets)
        self.key = QLineEdit(); self.key.setEchoMode(QLineEdit.EchoMode.Password); self.key.setPlaceholderText('The network’s password'); self.key.returnPressed.connect(self.join); self.key.hide(); left.addWidget(self.key); self.said = self.label(''); left.addWidget(self.said); left.addLayout(self.row(self.button('Look again', self.scan), self.button('Disconnect', self.cut)))
        left.addWidget(self.label('Your computer gives a made-up hardware address to each network, and doesn’t send its name. The network can still see which addresses you connect to. This isn’t built to hide you from somebody who’s looking for you. If you need that, use Tails.')); left.addStretch(1)
        right.addWidget(self.label('Picture', 'mid')); self.pics = [self.button(t, lambda n=n: self.picture(n)) for n, t in (('head', 'Karl-Marx-Stadt'), ('face', 'The hall'), ('moon', 'Nine days'), ('two', 'Worker and Kolkhoz Woman'))]; right.addLayout(self.row(*self.pics[:2])); right.addLayout(self.row(*self.pics[2:]))
        right.addSpacing(18); right.addWidget(self.label('Sound', 'mid')); s = QSlider(Qt.Orientation.Horizontal); s.setMaximum(100); m = re.search(r'([\d.]+)', run('wpctl', 'get-volume', '@DEFAULT_AUDIO_SINK@', wait=2)[1]); s.setValue(int(float(m[1]) * 100) if m else 0); s.setEnabled(bool(m)); s.valueChanged.connect(lambda v: run('wpctl', 'set-volume', '@DEFAULT_AUDIO_SINK@', f'{v}%')); s.setFixedHeight(34); right.addWidget(s); m or right.addWidget(self.label('No speakers or headphones that it knows how to use.'))
        _, o, _ = run('brightnessctl', '-m', '-c', 'backlight', wait=2); o = o.split(',')
        if len(o) > 4: right.addSpacing(18); right.addWidget(self.label('Brightness', 'mid')); s = QSlider(Qt.Orientation.Horizontal); s.setRange(3, 100); s.setValue(int(o[3].strip('%') or 50)); s.valueChanged.connect(lambda v: run('brightnessctl', '-c', 'backlight', 'set', f'{v}%')); s.setFixedHeight(34); right.addWidget(s)
        right.addSpacing(18); right.addWidget(self.label('Keyboard', 'mid')); self.boards = QListWidget(); self.boards.setFixedHeight(170); [self.boards.addItem(n) for n, _ in self.BOARDS]; self.boards.itemClicked.connect(self.board); self.boards.itemActivated.connect(self.board); right.addWidget(self.boards); right.addWidget(self.label('Where there are two alphabets, Alt and Shift together change from one to the other.'))
        right.addSpacing(18); right.addWidget(self.label('Clock', 'mid')); self.zones = QListWidget(); self.zones.setFixedHeight(150); self.find = QLineEdit(); self.find.setPlaceholderText('A city near you'); self.find.textChanged.connect(self.zone_list); right.addWidget(self.find); right.addWidget(self.zones); self.zones.itemClicked.connect(self.zone); self.zones.itemActivated.connect(self.zone); self.zone_list(''); right.addStretch(1)
        self.marks(); self.scan(); self.wait = None

    def marks(self):
        for b, n in zip(self.pics, ('head', 'face', 'moon', 'two')): b.setProperty('on', '1' if n == self.os.look.name else '0'); b.style().unpolish(b); b.style().polish(b)
    def picture(self, n): self.os.look.name = n; self.os.desk.cut(); self.os.desk.update(); [s.paint_() for s in self.os.sheets.values()]; self.marks(); self.os.band.update()
    def board(self, i): n = dict(self.BOARDS)[i.text()]; run('setxkbmap', '-layout', n, '-option', '', '-option', 'grp:alt_shift_toggle' if ',' in n else ''); self.os.band.say(f'Keyboard: {i.text()}')

    def zone_list(self, t):
        self.zones.clear(); z = ZONES(); t = t.lower().replace(' ', '_'); [self.zones.addItem(x.replace('_', ' ')) for x in z if t in x.lower()][:0]

    def zone(self, i): os.environ['TZ'] = i.text().replace(' ', '_'); time.tzset(); self.os.band.update(); self.os.band.say(f'It’s {time.strftime("%H:%M")} there. Programs that are already open will keep the old time.')

    def scan(self):
        self.said.setText(''); self.p = QProcess(self); self.p.finished.connect(self.seen); self.p.start('nmcli', ['-t', '-f', 'IN-USE,SIGNAL,SECURITY,SSID', 'device', 'wifi', 'list', '--rescan', 'yes']); self.status()

    def status(self):
        n = self.os.band.state.get('net', 'not connected'); wifi = 'wifi' in run('nmcli', '-t', '-f', 'TYPE', 'device', wait=3)[1]
        self.now.setText('Connected by cable.' if n == 'cable' else f'Connected to {n}.' if n != 'not connected' else 'Not connected. Choose a network, or plug in a cable.' if wifi else 'It can’t find a Wi-Fi card that it knows how to use. A cable should work, and so should a phone sharing its connection by USB.')

    def seen(self):
        o = bytes(self.p.readAllStandardOutput().data()).decode(errors='replace'); best = {}
        for l in o.splitlines():
            q = re.split(r'(?<!\\):', l, maxsplit=3)
            if len(q) == 4 and q[3] and (q[3] not in best or int(q[1] or 0) > best[q[3]][1]): best[q[3]] = (q[0] == '*', int(q[1] or 0), q[2])
        self.nets.clear()
        for s, (on, sig, sec) in sorted(best.items(), key=lambda x: (-x[1][0], -x[1][1])):
            n = re.sub(r'\\(.)', r'\1', s); i = QListWidgetItem('/' * max(1, round(sig / 14)) + '   ' + n + ('' if sec else '   (open to anybody)') + ('   connected' if on else '')); i.setData(256, (n, sec, on)); self.nets.addItem(i)

    def pick(self, i): self.want = i.data(256); self.key.setVisible(bool(self.want[1]) and not self.want[2]); self.key.clear(); (self.key.setFocus() if self.key.isVisible() else None if self.want[2] else self.join())

    def join(self):
        n, sec, _ = self.want; self.said.setText(f'Connecting to {n}…'); q = self.j = QProcess(self); a = ['--wait', '40', 'device', 'wifi', 'connect', n]
        if sec: a = ['--ask'] + a
        def done(code): self.key.clear(); self.os.band.look(); self.status(); self.said.setText('' if code == 0 else 'That didn’t work. Check the password and try again.'); code == 0 and (self.key.hide(), self.scan())
        q.finished.connect(done); q.start('nmcli', a); sec and (q.write((self.key.text() + '\n').encode()), q.closeWriteChannel())

    def cut(self):
        for l in run('nmcli', '-t', '-f', 'DEVICE,TYPE,STATE', 'device', wait=3)[1].splitlines():
            d, t, s = (l.split(':') + ['', ''])[:3]
            if t in ('wifi', 'ethernet') and s == 'connected': run('nmcli', 'device', 'disconnect', d)
        self.os.band.look(); self.status(); self.scan()


def ZONES(_=[]):
    if not _: _.extend(l.split('\t')[2].strip() for l in read('/usr/share/zoneinfo/zone1970.tab').splitlines() if not l.startswith('#') and l.count('\t') >= 2); _.sort(); _.insert(0, 'UTC')
    return _


def small(n): return f'{n / 1e6:.1f} MB' if n > 1e6 else f'{max(1, n // 1000)} KB'


class Write(Sheet):
    def __init__(self, os_, path=None):
        super().__init__(os_, 'Write'); (HOME / 'Written').mkdir(exist_ok=True); v = self.v = QVBoxLayout(self); self.n = 0; self.m = 60; self.path = path; self.t = QPlainTextEdit(); self.t.setFont(text(23)); self.t.setStyleSheet('font-size: 23px'); self.t.setPlaceholderText('Write'); self.t.setCursorWidth(3); self.t.setFrameShape(QFrame.Shape.NoFrame); v.addWidget(self.t, 1)
        self.count = QLabel(); h = QHBoxLayout(); h.setContentsMargins(4, 0, 4, 0); h.setSpacing(30); [h.addWidget(self.button(*b)) for b in (('A new sheet', self.fresh), ('Open another', self.other), ('Keep it on a stick', lambda: (self.save(), self.os.open('Keep'))))]; h.addStretch(1); h.addWidget(self.count); v.addLayout(h)
        self.later = QTimer(self); self.later.setSingleShot(True); self.later.setInterval(700); self.later.timeout.connect(self.save); self.t.textChanged.connect(lambda: (self.later.start(), self.words())); path and self.t.setPlainText(read(path)); self.words()

    def resizeEvent(self, e): super().resizeEvent(e); self.m = max(60, (self.width() - 820) // 2); self.t.setViewportMargins(0, 20, 0, 40); self.v.setContentsMargins(self.m, 24, self.m, 18)
    def paintEvent(self, e): self.marks_in(self.n, 2000, QRect(self.m - 44, 0, self.width() - 2 * self.m + 88, self.height()))
    def words(self): n = len(self.t.toPlainText().split()); self.count.setText(f'{n:,} word{"" if n == 1 else "s"}. Each one leaves a stroke.'); self.n = min(n, 2000); self.update()

    def save(self):
        t = self.t.toPlainText()
        if not t.strip(): return
        if not self.path:
            n = re.sub(r'[^\w \-]', '', t.strip().split('\n')[0])[:40].strip() or 'Sheet'; p = HOME / 'Written' / f'{n}.txt'; i = 2
            while p.exists(): p = HOME / 'Written' / f'{n} {i}.txt'; i += 1
            self.path = p
        self.path.write_text(t, 'utf-8')

    def fresh(self): self.save(); self.path = None; self.t.clear(); self.t.setFocus()

    def other(self):
        self.save(); m = QMenu(self); L = [p for r in [HOME / 'Written', *(Path('/stick').iterdir() if Path('/stick').is_dir() else [])] for p in sorted(r.glob('*.txt'))][:40]; [m.addAction(p.name, lambda p=p: self.load(p)) for p in L]; L or m.addAction('There’s nothing here yet').setEnabled(False); m.exec(self.mapToGlobal(QPoint(60, self.height() - 60 - 28 * max(1, len(L)))))

    def load(self, p): self.path = None; self.t.setPlainText(read(p)); self.path = p
    def closeEvent(self, e): self.save(); super().closeEvent(e)


class Keep(Sheet):
    WAIT = 'Plug in a second USB stick. The one this machine started from can’t be written on.'

    def __init__(self, os_):
        super().__init__(os_, 'Keep'); a = b = self.v = QVBoxLayout(self); a.setSpacing(14)
        a.addWidget(self.label('Here for now', 'big')); a.addWidget(self.label('These go when you switch off. Mark the ones you want to take with you. The picture has a stroke for each kilobyte.')); self.files = QListWidget(); a.addWidget(self.files, 1); b.addWidget(self.label('Other sticks', 'mid')); self.sticks = QListWidget(); self.sticks.setFixedHeight(90); b.addWidget(self.sticks); self.said = self.label(self.WAIT); b.addWidget(self.said)
        b.addLayout(self.row(self.button('Copy them over', self.copy), self.button('Bring its files here', self.bring))); b.addLayout(self.row(self.button('Let the stick go', self.close_)))
        b.addWidget(self.label('Always let it go before you pull it out, or the last of what you copied may not be there.')); self.t = QTimer(self); self.t.timeout.connect(self.look); self.t.start(2500); self.have = None; self.look()

    def showEvent(self, e): self.look(); super().showEvent(e)
    def resizeEvent(self, e): super().resizeEvent(e); self.v.setContentsMargins(60, 40, int(self.width() * .6), 40)
    def paintEvent(self, e): self.marks_in(min(3000, sum(1 + x[1] // 1000 for x in self.have or [])), 3000, QRect(0, 0, int(self.width() * .4) + 30, self.height()))

    def look(self):
        if self.have is not None and not self.isActiveWindow() and self.sender() is self.t: return
        L = [p for d in ('Written', 'Downloads') for p in sorted((HOME / d).rglob('*')) if p.is_file()]; k = [(str(p), p.stat().st_size) for p in L]
        if k != self.have:
            on = {self.files.item(i).data(256) for i in range(self.files.count()) if self.files.item(i).checkState() == Qt.CheckState.Checked}; old = {x[0] for x in self.have or []}; self.have = k; self.files.clear()
            for p, n in k: i = QListWidgetItem(f'{Path(p).name}   {small(n)}'); i.setData(256, p); i.setCheckState(Qt.CheckState.Checked if p in on or p not in old else Qt.CheckState.Unchecked); self.files.addItem(i)
        s = [l.split('\t') for l in run('sudo', '-n', '/usr/lib/sovnet-os/stick', 'list')[1].splitlines()]; names = [f'{x[1] or "A stick with no name"}   {int(x[2]) / 1000:.0f} GB' for x in s if len(x) == 4]
        if [self.sticks.item(i).text() for i in range(self.sticks.count())] != names: self.sticks.clear(); [self.sticks.addItem(n) for n in names]; names and self.sticks.setCurrentRow(0); self.said.setText(('That one, ' + (s[0][1] or 'with no name') + ', is ready.') if names else self.WAIT)
        self.found = s

    def there(self):
        i = self.sticks.currentRow()
        if i < 0: self.said.setText('It can’t see another stick yet.'); return None
        d = self.found[i]; c, o, _ = (0, d[3], '') if d[3] else run('sudo', '-n', '/usr/lib/sovnet-os/stick', 'open', d[0], wait=30); self.look()
        if c or not o.strip(): self.said.setText('That stick wouldn’t open. It may be damaged, or in a format this system doesn’t know.'); return None
        return Path(o.strip())

    def copy(self):
        d = self.there()
        if not d: return
        L = [Path(self.files.item(i).data(256)) for i in range(self.files.count()) if self.files.item(i).checkState() == Qt.CheckState.Checked]; to = d / 'From Sovnet OS'; n = 0
        try:
            to.mkdir(exist_ok=True)
            for p in L:
                q = to / p.name; k = 2
                while q.exists() and q.read_bytes() != p.read_bytes(): q = to / f'{p.stem} {k}{p.suffix}'; k += 1
                shutil.copyfile(p, q); n += 1
            run('sync', wait=120); self.said.setText(f'{n} file{"" if n == 1 else "s"} copied, into a folder called From Sovnet OS. Let the stick go before you pull it out.' if n else 'Nothing’s marked.')
        except OSError as e: self.said.setText(f'It stopped after {n}: {e.strerror}.')

    def bring(self):
        d = self.there()
        if not d: return
        L = [p for p in d.rglob('*') if p.is_file() and p.stat().st_size < 60e6 and not p.name.startswith('.')][:200]; t = HOME / 'Downloads'; [shutil.copyfile(p, t / p.name) for p in L]; self.said.setText(f'{len(L)} files brought over, leaving out any above 60 MB.'); self.look()

    def close_(self):
        i = self.sticks.currentRow()
        if i >= 0: c = 0 if not self.found[i][3] else run('sudo', '-n', '/usr/lib/sovnet-os/stick', 'close', self.found[i][0], wait=120)[0]; self.said.setText('You can pull it out now.' if c == 0 else 'Something’s still using it. Close it and try again.'); self.look()


class System:
    def __init__(self, app): self.app = app; self.look = Look(); self.sheets = {}; self.band = Band(self); self.desk = Desk(self); [(HOME / d).mkdir(exist_ok=True) for d in ('Written', 'Downloads')]

    def lay(self):
        g = self.app.primaryScreen().geometry(); self.desk.setGeometry(g); self.desk.show(); self.band.setGeometry(g.x(), g.y(), g.width(), Band.TALL); self.band.show(); i = f'{int(self.band.winId()):#x}'; r = self.app.primaryScreen().devicePixelRatio(); t = int(Band.TALL * r); w = int(g.width() * r)
        run('xprop', '-id', i, '-f', '_NET_WM_STRUT_PARTIAL', '32c', '-set', '_NET_WM_STRUT_PARTIAL', f'0,0,{t},0,0,0,0,0,0,{w - 1},0,0'); run('xprop', '-id', i, '-f', '_NET_WM_STRUT', '32c', '-set', '_NET_WM_STRUT', f'0,0,{t},0'); QTimer.singleShot(200, self.desk_now)

    def busy(self): return self.band.active if any(i == self.band.active for i, _ in self.band.wins) else ''

    def desk_now(self):
        run('wmctrl', '-k', 'off'); [run('xdotool', 'windowminimize', i) for i, _ in self.band.wins]; self.desk.activateWindow(); self.desk.setFocus(); self.band.update(); self.desk.tick()

    def page(self, name, url):
        for i, t in self.band.wins:
            if t == name: run('wmctrl', '-i', '-a', i); return
        self.band.say(f'Opening {name}…'); start(sys.executable, str(HERE / 'page.py'), name, url, self.look.name)

    def open(self, w):
        if w == 'Browse': self.band.say('Opening the browser…'); start('/opt/sovnet/sovnet')
        elif w == 'Read': self.page(w, NEAR + '/read/#' + self.look.name)
        elif w == 'Plan': self.page(w, NEAR + '/plan/world/')
        elif w == 'Play': self.page(w, NEAR + '/lights-out/')
        elif w == 'Talk': self.page(w, SITE + '/rooms/')
        elif w == 'Ask': self.page(w, SITE + '/librarian/')
        else:
            s = self.sheets.get(w)
            if not s: s = self.sheets[w] = {'Set': Set, 'Write': Write, 'Keep': Keep}[w](self)
            s.showMaximized(); s.raise_(); s.activateWindow()


def main():
    app = QApplication(sys.argv); app.setQuitOnLastWindowClosed(False)
    for f in (HERE / 'fonts').glob('*.ttf'): QFontDatabase.addApplicationFont(str(f))
    app.setFont(text(15)); s = System(app); s.lay(); g = app.primaryScreen(); g.geometryChanged.connect(lambda *_: s.lay()); app.primaryScreenChanged.connect(lambda *_: s.lay())
    return app.exec()


sys.exit(main())
