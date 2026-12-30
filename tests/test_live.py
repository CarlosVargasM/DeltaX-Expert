import io, json, tempfile, time, unittest, wave
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError
import numpy as np
from expert.listening import RATE, Phrases, ServiceError, Transcriber, explain, same_speech, to_mono16k
from expert.live import Documents, LiveMeeting, pieces
from expert.provider import OpenAIProvider

def tone(seconds,level=4000): return (np.sin(np.arange(int(RATE*seconds))/6)*level).astype(np.int16)
def hush(seconds,level=30): return (np.random.default_rng(1).normal(0,level,int(RATE*seconds))).astype(np.int16)
def http(code,body): return HTTPError("u",code,"x",Message(),io.BytesIO(json.dumps(body).encode()))

class Listening(unittest.TestCase):
    def test_phrases_split_at_pauses(self):
        p=Phrases(); got=[]
        for part in (hush(1),tone(2),hush(1),tone(1),hush(.3),tone(1),hush(1),tone(.1),hush(1)): got+=p.feed(part)
        self.assertEqual([round(len(x)/RATE) for x in got],[3,3])
    def test_long_speech_is_cut_and_noise_ignored(self):
        speech=(tone(40)*np.abs(np.sin(np.arange(40*RATE)*np.pi*4/RATE))).astype(np.int16)  # syllables, no pause
        self.assertIn(len(Phrases().feed(speech)),(2,3))
        p=Phrases(); p.feed(hush(30,300))
        self.assertEqual(p.feed(hush(10,300)),[])
        self.assertEqual(len(p.feed(np.concatenate([tone(2),hush(1,300)]))),1)
    def test_resample(self):
        for rate,ch in ((48000,2),(44100,2),(16000,1),(8000,1)):
            x=(np.sin(2*np.pi*440*np.arange(rate)/rate)*8000).astype(np.int16)
            y=to_mono16k(np.repeat(x,ch).tobytes(),ch,rate)
            self.assertEqual(len(y),RATE)
            self.assertAlmostEqual(np.abs(np.fft.rfft(y)).argmax(),440,delta=2)
            self.assertGreater(np.abs(y).max(),7500)
    def test_transcriber_request(self):
        seen={}
        class R(io.BytesIO): pass
        def opener(r,timeout): seen.update(r=r); return R(b'{"text":" Hola "}')
        self.assertEqual(Transcriber("k",opener=opener)(tone(1)),"Hola")
        body=seen["r"].data
        for part in (b"gpt-transcribe",b'name="languages[]"\r\n\r\nen',b'filename="audio.wav"'): self.assertIn(part,body)
        start=body.index(b"RIFF")
        self.assertEqual(wave.open(io.BytesIO(body[start:])).getframerate(),RATE)
    def test_errors(self):
        self.assertTrue(explain(http(401,{})).fatal)
        self.assertTrue(explain(http(429,{"error":{"code":"insufficient_quota"}})).fatal)
        self.assertFalse(explain(http(429,{})).fatal); self.assertFalse(explain(OSError()).fatal)
    def test_echo(self):
        self.assertTrue(same_speech("What is the price per credit?","what's the price per credit"))
        self.assertFalse(same_speech("What is the price per credit?","The meeting is next Monday"))

class Live(unittest.TestCase):
    def meeting(self,provider,transcribe=lambda s:"",**k):
        self.events=[]
        return LiveMeeting(provider,transcribe,lambda a,b:self.events.append((a,b)),wait=lambda s:None,**k)
    def until(self,kind,n=1):
        end=time.time()+5
        while time.time()<end:
            got=[b for a,b in self.events if a==kind]
            if len(got)>=n: return got
            time.sleep(.01)
        self.fail("no "+kind)
    def test_question_gets_cited_answer_once(self):
        calls=[]
        def provider(prompt,data):
            calls.append(data)
            return '```json\n'+json.dumps({"questions":[{"question":"¿Cuál es el precio por crédito?","evidence":"price","language":"en","answer_es":"Siete dólares.","answer_en":"Seven dollars.","citations":[1],"basis":"documents","missing":""}]})+'\n```'
        class Docs:
            def search(self,q): return [{"source_type":"document","source_file":"precios.pdf","chunk_index":1,"text":"US$7"}]
        m=self.meeting(provider,lambda s:"What is the price per credit?",documents=Docs())
        m.hear("Reunión",tone(1)); card=self.until("answer")[0]
        self.assertEqual((card["es"],card["en"],card["sources"],card["basis"]),("Siete dólares.","Seven dollars.",["precios.pdf"],"documents"))
        m.add("Reunión","So, tell me again the price please"); 
        while len(calls)<2: time.sleep(.01)
        m.stop(); self.assertEqual(len(self.until("answer")),1)
        self.assertIn("¿Cuál es el precio por crédito?",calls[1]["already_answered"])
    def test_invalid_citation_is_not_shown_as_source(self):
        m=self.meeting(lambda p,d:'{"questions":[{"question":"¿Qué hora es?","answer_es":"No lo sé","citations":[9],"basis":"documents"}]}')
        m.add("Reunión","¿Qué hora es?"); c=self.until("answer")[0]; m.stop()
        self.assertEqual((c["sources"],c["basis"]),([],"general"))
    def test_own_voice_and_loudspeaker_echo(self):
        calls=[]
        m=self.meeting(lambda p,d:calls.append(d) or '{"questions":[]}')
        m.add("Yo","Voy a presentar el proyecto ahora"); time.sleep(.1); self.assertEqual(calls,[])
        m.add("Reunión","How many farmers are in the network?"); m.add("Yo","how many farmers are in the network")
        m.add("Yo","When does the pilot start in Panama"); m.add("Reunión","When does the pilot start in Panama?")
        m.stop()
        self.assertEqual([t["speaker"] for t in m.turns],["Yo","Reunión","Reunión"])
        self.until("echo")
    def test_recovers_after_network_failure_and_reports_fatal(self):
        n=[0]
        def flaky(s):
            n[0]+=1
            if n[0]<=3: raise OSError()
            return "Seguimos aquí"
        m=self.meeting(lambda p,d:'{"questions":[]}',flaky)
        m.hear("Yo",tone(1)); self.assertFalse(self.until("problem")[0]["fatal"])
        m.hear("Yo",tone(1)); self.until("turn"); self.until("ok"); m.stop()
        def bad(s): raise http(401,{})
        m=self.meeting(lambda p,d:"{}",bad); m.hear("Yo",tone(1)); self.assertTrue(self.until("problem")[0]["fatal"]); m.stop()
    def test_long_meeting_is_summarized_and_nothing_lost(self):
        sizes=[]
        def provider(p,d):
            if "new_turns" in d: sizes.append(len(d["turns"])); return '{"questions":[]}'
            return "Resumen parcial" if "Actualiza" in p else json.dumps({"summary":"Fin","agreements":["A"],"tasks":[{"task":"T","owner":None,"due":""}],"open_questions":[]})
        m=self.meeting(provider)
        for i in range(300):
            m.add("Reunión","Intervención distinta número %d sobre %s"%(i,"abcdefghij"[i%10]*9))
            if i%5==0: time.sleep(.01)
        time.sleep(.3); m.stop()
        self.assertEqual(len(m.turns),300); self.assertEqual(m.context.summary,"Resumen parcial")
        self.assertGreater(m.summarized,0)
        r=m.minutes(); self.assertEqual(r["tasks"],[{"task":"T","owner":"Sin definir","due":"Sin definir"}])
        with tempfile.TemporaryDirectory() as f:
            from docx import Document
            text="\n".join(p.text for p in Document(m.save(f,r)).paragraphs)
            self.assertIn("número 299",text); self.assertIn("Acuerdos",text)
            self.assertTrue(m.save(Path(f)/"otra",None).exists())
    def test_ask(self):
        m=self.meeting(lambda p,d:'{"answer_es":"Son 125","citations":[],"basis":"conversation","missing":""}')
        self.assertEqual(m.ask("¿Cuántos?")["basis"],"conversation"); m.stop()

class Extras(unittest.TestCase):
    meeting=Live.meeting; until=Live.until
    def test_answers_never_wait_for_voices_or_notes(self):
        import threading
        gate=threading.Event()
        class Slow:
            def identify(self,x): gate.wait(5); return 1
        def provider(p,d):
            if "previous_notes" in d: gate.wait(5); return '{"points":["x"]}'
            return '{"questions":[{"question":"¿Cuánto cuesta?","answer_es":"Siete","citations":[]}]}'
        m=self.meeting(provider,lambda s:"¿Cuánto cuesta el crédito?",voices=Slow())
        note=threading.Thread(target=m.update_notes,args=(0,)); note.start()
        t=time.time(); m.hear("Reunión",tone(1)); self.until("answer"); self.assertLess(time.time()-t,.5)
        self.assertFalse(gate.is_set()); gate.set(); self.until("speaker"); self.until("notes"); note.join(); m.stop()
    def test_names(self):
        class Two:
            def identify(self,x): return 1 if x[0]==1 else 2
        m=self.meeting(lambda p,d:'{"questions":[]}',voices=Two())
        for i,(who,v) in enumerate((("Reunión",1),("Reunión",2),("Reunión",1),("Yo",1))): m.add(who,"Frase número %d completamente propia %s"%(i,"abcd"[i]*20),samples=np.full(9,v))
        self.until("speaker",3); self.assertTrue(m.rename(0,"Ana")); self.assertFalse(m.rename(3,"Yo no"))
        m.add("Reunión","Otra intervención posterior",samples=np.full(9,1)); m.stop()
        self.assertEqual([t["speaker"] for t in m.turns],["Ana","Persona 2","Ana","Yo","Ana"])
    def test_notes_are_incremental_and_survive_bad_reply(self):
        seen=[]; replies=['{"points":["A"],"decisions":[],"tasks":[]}','{}','{"points":["A","B"]}']
        def provider(p,d):
            if "previous_notes" not in d: return '{"questions":[]}'
            seen.append((len(d["new_turns"]),d["previous_notes"]["points"])); return replies[len(seen)-1]
        m=self.meeting(provider)
        for i in range(4): m.add("Yo","Uno %d"%i)
        self.assertTrue(m.update_notes()); self.assertFalse(m.update_notes())
        for i in range(5): m.add("Yo","Dos %d"%i)
        with self.assertRaises(ValueError): m.update_notes()
        self.assertTrue(m.update_notes()); m.stop()
        self.assertEqual(seen,[(4,[]),(5,["A"]),(5,["A"])]); self.assertEqual(m.notes["points"],["A","B"])
    def test_voices_do_not_guess(self):
        from expert.voices import Voices
        a,b=np.eye(4)[0],np.eye(4)[1]
        table={1:a,2:b,3:.4*a+.9*np.eye(4)[2]}
        v=Voices(lambda x:table[int(x[0])])
        def say(k,seconds): return v.identify(np.full(int(seconds*16000),k,np.int16))
        self.assertEqual([say(1,3),say(2,1.5),say(2,3),say(1,1.5),say(3,3),say(1,.5)],[1,None,2,1,None,None])

class Docs(unittest.TestCase):
    def test_documents(self):
        def transport(url,key,payload):
            texts=payload["input"] if isinstance(payload["input"],list) else [payload["input"]]
            return {"data":[{"index":i,"embedding":[1.0 if "precio" in t else 0.01,1.0 if "agua" in t else 0.01]} for i,t in enumerate(texts)]}
        with tempfile.TemporaryDirectory() as f:
            for n,t in (("a.txt","El precio es siete"),("b.txt","El agua es del río")): (Path(f)/n).write_text(t,encoding="utf-8")
            d=Documents("k",transport)
            for n in ("a.txt","b.txt"): d.add(Path(f)/n)
            self.assertEqual([c["source_file"] for c in d.search("precio")],["a.txt"])
    def test_pieces_cover_everything(self):
        text=" ".join("palabra%d."%i for i in range(2000))
        got=" ".join(pieces(text)); self.assertTrue(all("palabra%d."%i in got for i in range(2000)))
    def test_provider_drops_unsupported_effort(self):
        sent=[]
        def transport(u,k,p):
            sent.append(p)
            if "reasoning" in p: raise http(400,{})
            return {"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"ok"}]}]}
        self.assertEqual(OpenAIProvider(key="k",transport=transport,effort="none")("p",{}),"ok"); self.assertEqual(len(sent),2)

if __name__=="__main__": unittest.main()
