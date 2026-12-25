"""One WarehouseFinder window per interactive Windows session."""
import ctypes
from ctypes import wintypes as W
import tkinter as tk
import win32gui
import win32con
import winerror
from i18n import tr, ASSETS

NAME = r'Local\LiuYonghui.WarehouseFinder.SingleInstance'
MARKER = 'LiuYonghui.WarehouseFinder.MainWindow'
kernel = ctypes.WinDLL('kernel32', use_last_error=True)
kernel.CreateMutexW.argtypes = (W.LPVOID, W.BOOL, W.LPCWSTR)
kernel.CreateMutexW.restype = W.HANDLE
kernel.CloseHandle.argtypes = (W.HANDLE,)
user = ctypes.WinDLL('user32', use_last_error=True)
user.SetPropW.argtypes = (W.HWND, W.LPCWSTR, W.HANDLE)
user.GetPropW.argtypes = (W.HWND, W.LPCWSTR)
user.GetPropW.restype = W.HANDLE


def acquire():
    # Keep only the primary handle until process exit. A prompt must never
    # keep the mutex alive after its original owner exits.
    ctypes.set_last_error(0)
    handle = kernel.CreateMutexW(None, False, NAME)
    err = ctypes.get_last_error()
    if not handle:
        raise ctypes.WinError(err)
    if err == winerror.ERROR_ALREADY_EXISTS:
        kernel.CloseHandle(handle)
        return None
    return handle


def mark(root):
    root.update_idletasks()
    hwnd = win32gui.GetParent(root.winfo_id()) or root.winfo_id()
    if not user.SetPropW(hwnd, MARKER, 1):
        raise ctypes.WinError(ctypes.get_last_error())


def primary_window():
    found = []
    def visit(hwnd, _):
        if user.GetPropW(hwnd, MARKER):
            found.append(hwnd)
    win32gui.EnumWindows(visit, None)
    return found[0] if found else None


def prompt():
    d = tk.Tk()
    d.withdraw()
    d.title('WarehouseFinder')
    d.iconbitmap(str(ASSETS/'scanner.ico'))
    d.resizable(False, False)
    navy = '#153950'
    d.configure(bg='white')
    d.option_add('*Font', ('Microsoft YaHei UI', 10))
    icon = tk.PhotoImage(file=str(ASSETS/'scanner.png'))
    tk.Label(d, image=icon, text='   WarehouseFinder', compound='left',
             bg=navy, fg='white', font=('Segoe UI', 15, 'bold'), pady=7).pack(fill='x')
    message = tk.Label(d, text=tr('alreadyRunning'), wraplength=410,
                       bg='white', fg=navy, padx=26, pady=24, justify='center')
    message.pack()
    buttons = tk.Frame(d, bg='white', padx=20, pady=14)
    buttons.pack()

    def restore(attempt=0):
        hwnd = primary_window()
        if not hwnd or not win32gui.IsWindowVisible(hwnd):
            if attempt < 30:
                show.configure(state='disabled')
                d.after(100, restore, attempt+1)
            else:
                message.configure(text=tr('retryLaunch'))
                show.configure(state='normal')
            return
        try:
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
        except win32gui.error:
            if win32gui.GetForegroundWindow() != hwnd:
                message.configure(text=tr('retryLaunch'))
                show.configure(state='normal')
                return
        d.destroy()

    def action(key, command, bg, fg):
        b = tk.Button(buttons, text=tr(key), command=command, bg=bg, fg=fg,
                      activebackground='#27536C', activeforeground='white',
                      relief='flat', cursor='hand2', padx=14, pady=6)
        b.pack(side='left', padx=5)
        return b

    show = action('showMain', restore, navy, 'white')
    cancel = action('cancel', d.destroy, '#E9EFF4', navy)
    d.bind('<Return>', lambda e: (cancel if d.focus_get()==cancel else show).invoke())
    d.bind('<Escape>', lambda e: d.destroy())
    d.update_idletasks()
    d.geometry('+%d+%d' % ((d.winfo_screenwidth()-d.winfo_reqwidth())//2,
                           (d.winfo_screenheight()-d.winfo_reqheight())//2))
    d.deiconify()
    show.focus_force()
    d.mainloop()
