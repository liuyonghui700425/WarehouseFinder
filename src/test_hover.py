import tkinter as tk
import win32api,win32gui
import alerts,i18n
from PIL import ImageGrab
root=tk.Tk()
root.withdraw()
i18n.lang='zh'
def wait(ms):
    root.after(ms,root.quit)
    root.mainloop()
old=win32api.GetCursorPos()
try:
    w=alerts.show(root,dict(alerts.DEFAULT,sound=False))
    wait(200)
    c=w.timer.face
    c.unbind('<Enter>')
    c.unbind('<Leave>')
    x=c.winfo_rootx()
    y=c.winfo_rooty()+c.winfo_height()//2
    fg=win32gui.GetForegroundWindow()
    for dx in [-15,10,102,175,245]:
        win32api.SetCursorPos((x+dx,y))
        wait(280)
        im=ImageGrab.grab(window=win32gui.GetParent(w.winfo_id()))
        pixel=im.getpixel((x+6-w.winfo_rootx(),y-w.winfo_rooty()))[:3]
        expected=alerts.GREEN if 0<=dx<c.winfo_width() else alerts.NAVY
        assert pixel==tuple(bytes.fromhex(expected[1:])),(dx,pixel,expected,win32gui.WindowFromPoint((x+dx,y)),c.winfo_id())
        assert fg==win32gui.GetForegroundWindow()
        print(dx,c['bg'],pixel,w.timer.paused,fg==win32gui.GetForegroundWindow())
finally:
    win32api.SetCursorPos(old)
    root.destroy()