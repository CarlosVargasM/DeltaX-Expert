from pathlib import Path
from dataclasses import dataclass, field
import csv
@dataclass
class MeetingProfile:
    name: str
    objective: str = ""
    participants: list[str] = field(default_factory=list)
    sources: dict[str,str] = field(default_factory=dict)
    def load(self, path):
        p=Path(path)
        self.sources[str(p.resolve())]=extract(p)
        return self.sources[str(p.resolve())]

def extract(path):
    p=Path(path); ext=p.suffix.lower()
    if ext==".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(p).pages)
    if ext==".docx":
        from docx import Document
        d=Document(p)
        return "\n".join([x.text for x in d.paragraphs]+[" | ".join(c.text for c in r.cells) for t in d.tables for r in t.rows])
    if ext==".xlsx":
        from openpyxl import load_workbook
        w=load_workbook(p,read_only=True,data_only=True)
        try: return "\n".join(s.title+"\n"+"\n".join(" | ".join("" if v is None else str(v) for v in r) for r in s.values) for s in w)
        finally: w.close()
    if ext==".pptx":
        from pptx import Presentation
        parts=[]
        for slide in Presentation(p).slides:
            for sh in slide.shapes:
                if sh.has_text_frame: parts.append(sh.text)
                if sh.has_table:
                    parts.extend(" | ".join(c.text for c in row.cells) for row in sh.table.rows)
        return "\n".join(parts)
    if ext==".csv":
        with p.open(encoding="utf-8-sig",newline="") as f: return "\n".join(" | ".join(r) for r in csv.reader(f))
    if ext==".txt": return p.read_text(encoding="utf-8-sig")
    raise ValueError("Formato no admitido: "+ext)
