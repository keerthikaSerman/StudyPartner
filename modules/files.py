import io
import re
import pymupdf
from docx import Document

def extract(file):
    data, name = file.getvalue(), file.name.lower()
    if name.endswith(".pdf"):
        return "\n".join(p.get_text() for p in pymupdf.open(stream=data, filetype="pdf"))
    if name.endswith(".docx"):
        d = Document(io.BytesIO(data))
        cells = [c.text for t in d.tables for r in t.rows for c in r.cells]
        return "\n".join([p.text for p in d.paragraphs] + cells)
    return data.decode("utf-8", errors="ignore")

def relevant(text, query, limit=8000):
    """Pick the units that share most words with the query."""
    parts = re.split(r"\n(?=\s*(?:unit|chapter|module)\b)", text, flags=re.I)
    words = set(re.findall(r"\w{3,}", query.lower()))
    parts.sort(key=lambda p: -sum(w in p.lower() for w in words))
    return "\n".join(parts)[:limit]
