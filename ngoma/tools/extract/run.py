"""Build public/data from your own copy of the hymn book.

    pip install pymupdf fonttools brotli
    python3 tools/extract/run.py <hymnbook.pdf> <bravura.woff2>
"""
import os, shutil, subprocess, sys
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
here = Path(__file__).resolve().parent
out = here.parents[1] / 'public' / 'data'
work = here / 'work'
work.mkdir(exist_ok=True)
pdf, font = (Path(a).resolve() for a in sys.argv[1:])
shutil.copy(pdf, work / 'h.pdf')
for script, *args in (['cache.py'], ['final.py'], ['lit2.py'], ['emit.py', '.', str(out), str(font)], ['audit.py']):
    subprocess.run([sys.executable, str(here / script), *args], cwd=work, check=True,
                   env={**os.environ, 'PYTHONPATH': str(here), 'PYTHONDONTWRITEBYTECODE': '1'})
