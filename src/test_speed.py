"""Synthetic device messages only. This test never registers for raw input."""
from types import SimpleNamespace
from unittest.mock import patch
from scanner import Reader, Keyboard

events=[]
reader=Reader.__new__(Reader)
reader.root=SimpleNamespace(after=lambda *args:None)
reader.mode='on'
reader.submit=events.append
reader.streams={}
from collections import deque
reader.pending=deque()
reader.timings(300,80)
reader.targets(['ABC','AB','ABCDEFG','002','WF-001'])
def key(c,ms,dev=1):
    with patch('scanner.user.GetMessageTime',return_value=ms):
        reader.process(dev,Keyboard(key=ord(c)))
        reader.dispatch()
def send(code,times):
    for char,stamp in zip(code+'\r',times,strict=True):
        key(char,stamp)

with patch('scanner.gui.GetForegroundWindow',return_value=1):
    send('ABC',[0,79,158,458])
    send('ABC',[500,580,660,670])
    send('ABC',[700,710,720,1021])
    send('AB',[1100,1110,1120])
    send('XABC',[1200,1210,1220,1230,1240])
    send('ABCDEFG',[1300,1310,1320,1621,1630,1640,1650,1660])
    assert events==['ABC'],events
    send('ABCDEFG',[2000,2010,2020,2320,2330,2340,2350,2360])
    for n,(a,b) in enumerate(zip('ABC\r','002\r')):
        key(a,2500+n*10)
        key(b,2500+n*10,2)
    assert events==['ABC','ABCDEFG','ABC','002'],events
    reader.mode='off'
    send('ABC',[3000,3010,3020,3030])
    assert len(events)==4
print('Timing thresholds, separate streams, partial input and stop OK')

# Route real RAWINPUT-shaped structures through the window handler, not just process().
import ctypes as c
from scanner import Header
def raw(dev,kind,char,ms):
    header=Header(kind,0,dev,0)
    payload=bytes(header)+bytes(Keyboard(key=ord(char)))
    def get_data(handle,cmd,buf,*args):
        c.memmove(buf,payload,len(payload))
        return len(payload)
    with patch('scanner.user.GetRawInputData',side_effect=get_data), patch('scanner.user.GetMessageTime',return_value=ms):
        reader.handle(0,255,0,1)
        reader.dispatch()

reader.mode='on'
events.clear()
with patch('scanner.gui.GetForegroundWindow',return_value=1),patch('scanner.gui.DefWindowProc',return_value=0):
    for i,(a,b) in enumerate(zip('ABC\r','002\r')):
        raw(None,1,a,10*i)
        raw(44,1,b,10*i)
    assert events==['ABC','002'],events
    for i,ch in enumerate('ABC\r'):
        raw(None,1,ch,500+100*i)
        raw(None,0,ch,500+10*i)
    assert len(events)==2
    reader.mode='off'
    for i,ch in enumerate('ABC\r'):
        raw(None,1,ch,900+10*i)
    assert len(events)==2
print('Null handle, identified keyboard, speed rejection and non-keyboard filtering OK')
