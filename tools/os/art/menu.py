"""The picture behind the start menu: the same strokes, when only a few have woken. menu.py OUT.png"""
import ctypes as C
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).parent; so = Path(tempfile.mkdtemp()) / 's.so'; subprocess.run(['gcc', '-O3', '-shared', '-fPIC', '-o', so, H / 'strokes.c', '-lm'], check=True); L = C.CDLL(str(so)); L.field.restype = C.c_void_p
w, h = 1920, 1080; a = np.zeros((h, w), np.uint32); f = L.field(w, h, 8000, (H / 'head.map').read_bytes(), 7); L.draw(C.c_void_p(f), a.ctypes.data_as(C.c_void_p), w, 0, 0, w, h, C.c_uint32(0xffe9dfca), C.c_uint32(0xff0b0806), C.c_uint32(0xffff3d14), 330, 0, C.c_float(0), C.c_float(-1), C.c_float(-1), C.c_float(0))
a[:220, :700] = 0xffe9dfca; a[660:, :690] = 0xffe9dfca       # clear paper under the words
Image.fromarray(np.dstack([(a >> 16) & 255, (a >> 8) & 255, a & 255]).astype(np.uint8)).quantize(16).convert('RGB').save(sys.argv[1], optimize=True)
