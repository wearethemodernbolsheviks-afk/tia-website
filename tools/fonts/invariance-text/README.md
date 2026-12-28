# Invariance Text

The site's reading font, drawn in code. `pen.py` holds the strokes, `latin.py` and `more.py` the letters.

    pip install fonttools brotli skia-pathops
    python3 build.py     # the variable font: weight, book to typewriter (MONO), slant
    python3 cuts.py      # files to install, and web files
    python3 site.py      # what the site loads: assets/fonts/InvarianceText-*, fonts.css, text-all.css
