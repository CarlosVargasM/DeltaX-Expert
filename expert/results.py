from dataclasses import dataclass
from pathlib import Path
from decimal import Decimal
@dataclass
class Table:
    headers: list[str]
    rows: list[list]
    def __post_init__(self):
        if not self.headers or any(len(r)!=len(self.headers) for r in self.rows): raise ValueError("Dimensiones inválidas")
def compare(labels, before, after):
    if not len(labels)==len(before)==len(after): raise ValueError("Dimensiones inválidas")
    return Table(["Concepto","Anterior","Actual","Variación"],[[k,a,b,Decimal(str(b))-Decimal(str(a))] for k,a,b in zip(labels,before,after)])
def calculate(a, op, b):
    a,b=Decimal(str(a)),Decimal(str(b))
    if op=="+": return a+b
    if op=="-": return a-b
    if op=="*": return a*b
    if op=="/": return a/b
    raise ValueError("Operación no admitida")
def indicator(actual, target):
    return {"actual":actual,"target":target,"ratio":calculate(actual,"/",target) if target else None}
def chart(labels, values, path):
    if len(labels)!=len(values): raise ValueError("Dimensiones inválidas")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots()
    try: ax.bar(labels,values); fig.tight_layout(); fig.savefig(path)
    finally: plt.close(fig)
def export(table, path, title="DeltaX-Expert"):
    p=Path(path); ext=p.suffix.lower()
    rows=[table.headers]+table.rows
    if ext==".docx":
        from docx import Document
        d=Document(); d.add_heading(title,0); t=d.add_table(rows=0,cols=len(table.headers))
        for row in rows:
            for c,v in zip(t.add_row().cells,row): c.text=str(v)
        d.save(p)
    elif ext==".xlsx":
        from openpyxl import Workbook
        w=Workbook()
        for row in rows:
            w.active.append([float(v) if isinstance(v,Decimal) else v for v in row])
            for c in w.active[w.active.max_row]:
                if isinstance(c.value,str): c.data_type="s"
        w.save(p)
    elif ext==".pptx":
        from pptx import Presentation
        from pptx.util import Inches
        d=Presentation()
        for start in range(0,max(1,len(table.rows)),10):
            slide=d.slides.add_slide(d.slide_layouts[5]); slide.shapes.title.text=title
            chunk=[table.headers]+table.rows[start:start+10]
            t=slide.shapes.add_table(len(chunk),len(table.headers),Inches(.4),Inches(1.5),Inches(9),Inches(.4*len(chunk))).table
            for i,row in enumerate(chunk):
                for j,v in enumerate(row): t.cell(i,j).text=str(v)
        d.save(p)
    elif ext==".pdf":
        from reportlab.platypus import SimpleDocTemplate, Table as PDFTable, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        from xml.sax.saxutils import escape
        styles=getSampleStyleSheet()
        SimpleDocTemplate(str(p)).build([Paragraph(escape(title),styles["Title"]),PDFTable([[Paragraph(escape(str(v)),styles["BodyText"]) for v in r] for r in rows],repeatRows=1)])
    else: raise ValueError("Formato no admitido")
