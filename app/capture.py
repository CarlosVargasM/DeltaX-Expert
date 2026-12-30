"""Windows audio: what the computer plays (loopback) and the microphone."""
import queue, threading, time
import numpy as np
from expert.listening import RATE, Phrases, to_mono16k

def devices(pa,module):
    """(microphones, computer outputs), default first. Each: {"index","name","rate","channels"}."""
    try: api=pa.get_host_api_info_by_type(module.paWASAPI)
    except OSError: return [],[]
    every=[pa.get_device_info_by_index(i) for i in range(pa.get_device_count())]
    every=[d for d in every if d["hostApi"]==api["index"] and d["maxInputChannels"]>0]
    names={d["index"]:d["name"] for d in (pa.get_device_info_by_index(i) for i in range(pa.get_device_count()))}
    speaker=names.get(api.get("defaultOutputDevice"),"\0")
    def pick(d): return {"index":d["index"],"name":d["name"].replace(" [Loopback]",""),"rate":int(d["defaultSampleRate"]),"channels":int(d["maxInputChannels"])}
    mics=sorted((d for d in every if not d.get("isLoopbackDevice")),key=lambda d:d["index"]!=api.get("defaultInputDevice"))
    outs=sorted((d for d in every if d.get("isLoopbackDevice")),key=lambda d:not d["name"].startswith(speaker))
    return [pick(d) for d in mics],[pick(d) for d in outs]

class Capture:
    """Reads one device and calls on_phrase(samples) after each pause."""
    def __init__(self,pa,module,device,on_phrase,on_lost):
        self.phrases,self.on_phrase,self.on_lost=Phrases(),on_phrase,on_lost
        self.blocks=queue.Queue(); self.device=device; self.running=True; self.level=0.0; self.paused=False
        def receive(data,count,when,status):
            self.blocks.put(data)
            return None,module.paContinue
        self.stream=pa.open(format=module.paInt16,channels=device["channels"],rate=device["rate"],input=True,
                            input_device_index=device["index"],frames_per_buffer=device["rate"]//20,stream_callback=receive)
        self.thread=threading.Thread(target=self._work,daemon=True); self.thread.start()
    def _work(self):
        silence=np.zeros(RATE//10,np.int16)
        while self.running:
            try: samples=to_mono16k(self.blocks.get(timeout=.1),self.device["channels"],self.device["rate"])
            except queue.Empty:
                samples=silence  # Windows sends nothing while the computer is silent
                try: alive=self.stream.is_active()
                except OSError: alive=False
                if not alive and self.running: self.running=False; self.on_lost(self.device["name"])
            if self.paused: samples=np.zeros(len(samples),np.int16)
            for phrase in self.phrases.feed(samples): self.on_phrase(phrase)
            self.level=self.phrases.level
        last=self.phrases.flush()
        if last is not None: self.on_phrase(last)
    def close(self):
        self.running=False
        self.thread.join(3)
        try: self.stream.stop_stream(); self.stream.close()
        except OSError: pass
