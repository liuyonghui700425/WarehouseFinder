import ctypes
import locale
import os
from pathlib import Path

LANGS = ('zh','en','de','ar','tr','pl','ro','fr','it','es','hu')
ASSETS = Path(__file__).parent
CONFIG = Path(os.environ['LOCALAPPDATA']) / 'WarehouseFinder' / 'language.txt'
texts = {}
for line in (ASSETS/'messages.txt').read_text('utf-8-sig').splitlines():
    key,*values = line.split('|')
    if len(values)!=len(LANGS) or not all(values) or key in texts:
        raise ValueError(key)
    texts[key]=dict(zip(LANGS,values))


def detect():
    if CONFIG.is_file():
        try:
            saved=CONFIG.read_text('utf8').strip()
            if saved in LANGS:
                return saved
        except (OSError,UnicodeError):
            pass
    loc=locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(),'en')
    code=loc.split('_')[0]
    return code if code in LANGS else 'en'


lang=detect()


def select(code):
    global lang
    CONFIG.parent.mkdir(parents=True,exist_ok=True)
    CONFIG.write_text(code,encoding='utf8')
    lang=code


def tr(key,*args):
    return texts[key][lang].format(*args)
