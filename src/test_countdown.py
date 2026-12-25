import tkinter as tk
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import alerts,i18n

root=tk.Tk()
root.withdraw()
errors=[]
root.report_callback_exception=lambda t,v,b:errors.append(str(v))
def wait(ms):
    root.after(ms,root.quit)
    root.mainloop()

with TemporaryDirectory() as d:
    i18n.CONFIG=Path(d)/'language.txt'
    alerts.config_path().write_text('{"timeout": 5}')
    prefs=alerts.load()
    assert prefs['pauseHover'] and prefs['timeout']==5
    for n in (0,3,5,10,15,20,30,60):
        alerts.persist(dict(prefs,timeout=n,pauseHover=False))
        assert alerts.load()==dict(prefs,timeout=n,pauseHover=False)
    prefs.update(sound=False,timeout=5)
    with patch.object(alerts.Countdown,'pointer_over_button',return_value=False), patch.object(alerts.Countdown,'inside',return_value=False) as pointer:
        a=alerts.show(root,prefs)
        for lang in i18n.LANGS:
            i18n.lang=lang
            a.translate_popup()
            assert a.timer.face.itemcget('seconds','text')==i18n.tr('countUnit',__import__('math').ceil(a.timer.remaining))
            assert i18n.tr('yes') in a.timer.button['text']
        i18n.lang='zh'
        assert a.timer.button['bg']==alerts.NAVY
        pointer.return_value=True
        wait(180)
        frozen=a.timer.remaining
        wait(1100)
        assert a.timer.remaining==frozen and a.timer.face.itemcget('seconds','fill')=='#FF6464'
        b=alerts.show(root,dict(prefs,timeout=3,pauseHover=False))
        assert b.timer.button['bg']==alerts.NAVY
        wait(3200)
        assert not b.winfo_exists() and a.winfo_exists()
        pointer.return_value=False
        wait(2300)
        assert a.timer.button['bg']==alerts.NAVY and not a.timer.paused
        a.timer.face.event_generate('<Enter>')
        assert a.timer.face['bg']==alerts.GREEN
        a.timer.face.event_generate('<Leave>')
        assert a.timer.face['bg']==alerts.NAVY
        a.timer.face.event_generate('<ButtonRelease-1>')
        wait(200)
        assert not a.winfo_exists() and not errors,errors
root.destroy()
print('Countdown settings, 11 languages, hover pause/resume, independent timers, navy and green, auto and manual close OK')
