from collections import deque
import ctypes as c
import win32gui as gui
import os

user = c.WinDLL("user32", use_last_error=True)
ptr = c.c_void_p
uint = c.c_uint

class Device(c.Structure):
    _fields_ = [('page',c.c_ushort),('usage',c.c_ushort),('flags',uint),('window',ptr)]

class Header(c.Structure):
    _fields_ = [('kind',uint),('size',uint),('device',ptr),('param',ptr)]

class Keyboard(c.Structure):
    _fields_ = [('scan',c.c_ushort),('flags',c.c_ushort),('reserved',c.c_ushort),
                ('key',c.c_ushort),('message',uint),('extra',uint)]

class Reader:
    def __init__(self,root,submit,status):
        self.root,self.submit,self.status=root,submit,status
        self.mode='off'
        wc=gui.WNDCLASS()
        wc.lpszClassName='WarehouseFinderInput'
        wc.lpfnWndProc=self.handle
        self.window=gui.CreateWindow(gui.RegisterClass(wc),'',0,0,0,0,0,0,0,0,None)

        self.streams={}
        self.index={}
        self.pending=deque()
        self.root.after(25,self.dispatch)
        self.gap=300
        self.mean=80

    def targets(self,codes):
        # Only the list's own values are stored. No reconstruction of unrelated text.
        self.index={}
        for code in codes:
            node=self.index
            for ch in code.strip().upper():
                node=node.setdefault(ch,{})
            node[None]=code
        self.clear()

    def clear(self):
        self.pending.clear()
        self.streams.clear()

    def dispatch(self):
        # Tk calls must stay out of the native WM_INPUT callback.
        self.root.after(25,self.dispatch)
        while self.pending and self.mode=='on':
            self.submit(self.pending.popleft())

    def timings(self,gap,mean):
        self.gap=gap
        self.mean=mean
        self.clear()

    def start(self):
        if self.index and self.mode=='off':
            self.register(0x100)
            self.mode='on'
            self.status()

    def stop(self):
        if self.mode=='on':
            self.register(1)
        self.mode='off'
        self.clear()
        self.status()


    def register(self,flags):
        d=Device(1,6,flags,self.window if flags!=1 else None)
        if not user.RegisterRawInputDevices(c.byref(d),1,c.sizeof(d)):
            raise c.WinError(c.get_last_error())

    def handle(self,hwnd,msg,w,l):
        if msg==255 and self.mode!='off':
            raw=c.create_string_buffer(128)
            size=uint(128)
            n=user.GetRawInputData(ptr(l),0x10000003,raw,c.byref(size),c.sizeof(Header))
            if n>=c.sizeof(Header)+c.sizeof(Keyboard):
                h=Header.from_buffer(raw)
                if h.kind==1:
                    k=Keyboard.from_buffer(raw,c.sizeof(Header))
                    # Null handles share stream 0, separate from every identified keyboard.
                    self.process(h.device or 0,k)
        return gui.DefWindowProc(hwnd,msg,w,l)

    def process(self,dev,k):
        if self.mode!='on' or k.key>=256:
            return
        foreground=gui.GetForegroundWindow()
        pid=uint()
        user.GetWindowThreadProcessId(ptr(foreground),c.byref(pid))
        if not foreground or pid.value==os.getpid():
            self.streams.pop(dev,None)
            return
        state=self.streams.get(dev)
        if state is None or state.window!=foreground:
            state=self.streams[dev]=Scan(self.index,foreground)
        state.keys[k.key]=0 if k.flags&1 else 128
        if k.flags&1 or k.key in (16,160,161):
            return
        stamp=user.GetMessageTime() & 0xffffffff
        if k.key==13:
            code=state.finish(stamp,self.gap,self.mean)
            self.streams.pop(dev,None)
            if code:
                self.pending.append(code)
            return
        if k.key in (8,9,27,17,18,91,92) or state.keys[17] or state.keys[18]:
            self.streams.pop(dev,None)
            return
        if state.last is not None and (stamp-state.last)&0xffffffff>self.gap:
            state.reset()
        if state.node is None:
            state.last=stamp
            return
        out=c.create_unicode_buffer(8)
        if user.ToUnicode(k.key,k.scan,state.keys,out,8,4)>0 and out.value.isprintable():
            state.advance(out.value,stamp)
        else:
            self.streams.pop(dev,None)


class Scan:
    """One keyboard stream, holding only a cursor into the active list."""
    def __init__(self,index,window):
        self.index=index
        self.window=window
        self.keys=(c.c_ubyte*256)()
        self.reset()

    def reset(self):
        self.node=self.index
        self.first=self.last=None
        self.count=0

    def advance(self,char,stamp):
        if not self.count:
            self.first=stamp
        self.last=stamp
        self.count+=1
        for symbol in char.upper():
            self.node=self.node.get(symbol) if self.node else None

    def finish(self,stamp,gap,mean):
        if self.count<3 or not self.node or ((stamp-self.last)&0xffffffff)>gap:
            return None
        elapsed=(self.last-self.first)&0xffffffff
        if elapsed<mean*(self.count-1):
            return self.node.get(None)
        return None
