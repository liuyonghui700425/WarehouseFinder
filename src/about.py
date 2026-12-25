from tkinter import ttk
from i18n import tr
import i18n

VERSION = "1.0.0"
AUTHOR = "Liu Yonghui"
COPYRIGHT = f"© 2026 {AUTHOR}"
RELEASES = ((VERSION,'v100'),('0.9.4','v94'),('0.9.3','v93'),('0.9.2','v92'),('0.9.1','v91'),('0.9.0','v9'),('0.8.0','v8'),('0.7.2','v72'),('0.7.1','v71'),('0.7.0','v7'),('0.6.3','v63'),('0.6.2','v62'),('0.6.1','v61'),('0.6.0','v6'),('0.5.1','v51'),('0.5.0','v5'),('0.4.0','v4'),('0.3.0','v3'),('0.2.0','v2'),('0.1.1','v1'),('0.1.0','v0'))


def render(page, icon):
    for widget in page.winfo_children():
        widget.destroy()
    anchor='e' if i18n.lang=='ar' else 'w'
    def line(text, **kw):
        ttk.Label(page,text=text,**kw).pack(anchor=anchor,pady=2)
    line(" WarehouseFinder", image=icon, compound="left", font=("Segoe UI",18,"bold"),foreground="#163247")
    line(f"{tr('name')}   ·   Windows {tr('edition')}   ·   V{VERSION}",foreground="#00695c")
    line(f"{tr('developer')}    {AUTHOR}")
    line(f"{COPYRIGHT}    {tr('rights')}")
    ttk.Separator(page).pack(fill="x",pady=6)
    line(tr('versions'),font=("Segoe UI",11,"bold"))
    for version,key in RELEASES:
        date="2026-12-22" if version in (VERSION,"0.9.4","0.9.3","0.9.2","0.9.1","0.9.0") else "2026-12-20" if version in ("0.8.0","0.7.2","0.7.1","0.7.0","0.6.3","0.6.2","0.6.1","0.6.0","0.5.1","0.5.0","0.4.0") else "2026-12-19"
        line(f"V{version}     {date}      {tr(key)}",wraplength=680)
