import sys, threading, time, types, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parents[1]/"app"))
from capture import Capture, devices

MODULE=types.SimpleNamespace(paInt16=8,paContinue=0,paWASAPI=13)
class Stream:
    def __init__(self,callback): self.callback,self.active=callback,True
    def is_active(self): return self.active
    def stop_stream(self): self.active=False
    def close(self): pass
class PA:
    def open(self,stream_callback,**k): self.stream=Stream(stream_callback); return self.stream

class CaptureTest(unittest.TestCase):
    def test_loopback_goes_silent_after_a_phrase(self):
        got,lost=[],[]
        pa=PA(); c=Capture(pa,MODULE,{"index":1,"name":"x","rate":48000,"channels":2},got.append,lost.append)
        voice=np.repeat((np.sin(np.arange(48000)/20)*6000).astype(np.int16),2)
        for i in range(0,96000,4800): pa.stream.callback(voice[i:i+4800].tobytes(),2400,None,0)
        end=time.time()+4   # Windows sends no data in silence; the phrase must still finish
        while not got and time.time()<end: time.sleep(.02)
        self.assertEqual(len(got),1); self.assertAlmostEqual(len(got[0])/16000,1.7,delta=.5)
        c.paused=True
        for i in range(0,96000,4800): pa.stream.callback(voice[i:i+4800].tobytes(),2400,None,0)
        time.sleep(1.2); self.assertEqual(len(got),1)
        pa.stream.active=False
        while not lost and time.time()<end+5: time.sleep(.02)
        self.assertEqual(lost,["x"]); c.close()
if __name__=="__main__": unittest.main()
