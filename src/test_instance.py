"""Run against two disposable copies of the packaged Windows app."""
import os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import win32gui as gui, win32con as C, win32process
import instance

def wait(fn):
    deadline=time.monotonic()+15
    while time.monotonic()<deadline:
        result=fn()
        if result:
            return result
        time.sleep(.08)
    raise AssertionError(fn)

def window(proc,title):
    def lookup():
        assert proc.poll() is None, proc.returncode
        handles=[]
        def check(w,_):
            if gui.IsWindowVisible(w) and win32process.GetWindowThreadProcessId(w)[1]==proc.pid and title(gui.GetWindowText(w)):
                handles.append(w)
        gui.EnumWindows(check,None)
        return handles[0] if handles else None
    return wait(lookup)

def key(w,vk):
    time.sleep(.25)
    gui.PostMessage(w,C.WM_KEYDOWN,vk,0)
    gui.PostMessage(w,C.WM_KEYUP,vk,0)

def check_languages():
    import i18n
    import tkinter as tk
    from unittest.mock import patch
    def inspect(d):
        d.update()
        message,buttons=d.winfo_children()[1:]
        show,cancel=buttons.winfo_children()
        assert message['text']==i18n.tr('alreadyRunning')
        assert show['text']==i18n.tr('showMain') and cancel['text']==i18n.tr('cancel')
        assert buttons.winfo_reqwidth()<=d.winfo_width()<=d.winfo_screenwidth()
        cancel.invoke()
    with patch.object(tk.Tk,'mainloop',inspect):
        for lang in i18n.LANGS:
            with patch.object(i18n,'lang',lang):
                instance.prompt()
    print('11 prompt layouts OK',flush=True)

def test(folder):
    assert not instance.primary_window(), 'Exit the existing single-instance build before testing'
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        for name in ('a','b'):
            shutil.copytree(folder,base/name,ignore=shutil.ignore_patterns('data','backups'))
        tasks=[]
        def start(name):
            path=base/name
            p=subprocess.Popen([str(path/'WarehouseFinder.exe')],cwd=path,env=dict(os.environ,LOCALAPPDATA=tmp))
            tasks.append(p)
            return p
        def main():
            p=start('a')
            w=window(p,lambda t:'WarehouseFinder' in t and ' · ' in t)
            wait(lambda:instance.primary_window()==w)
            return p,w
        def other(name='b'):
            p=start(name)
            return p,window(p,lambda t:t=='WarehouseFinder')
        try:
            a,w=main()
            gui.ShowWindow(w,C.SW_MINIMIZE)
            wait(lambda:gui.IsIconic(w))
            b,d=other('a')
            key(d,C.VK_ESCAPE)
            assert b.wait(5)==0 and gui.IsIconic(w)
            print('same path cancel OK',flush=True)
            b,d=other()
            key(d,C.VK_RETURN)
            assert b.wait(6)==0
            wait(lambda:not gui.IsIconic(w))
            assert instance.primary_window()==w and not (base/'b/data/WarehouseFinder.db').exists()
            print('copy restore OK, foreground',gui.GetForegroundWindow()==w,flush=True)
            gui.PostMessage(w,C.WM_CLOSE,0,0)
            assert a.wait(6)==0
            a,w=main()
            print('normal restart OK',flush=True)
            b,d=other()
            a.kill()
            a.wait(5)
            a,w=main()
            gui.PostMessage(d,C.WM_CLOSE,0,0)
            assert b.wait(5)==0
            print('crash restart with stale prompt OK',flush=True)
            gui.PostMessage(w,C.WM_CLOSE,0,0)
            assert a.wait(6)==0
        finally:
            for p in tasks:
                if p.poll() is None:
                    p.kill()
                    p.wait()

if __name__=='__main__':
    check_languages()
    test(Path(sys.argv[1]))
