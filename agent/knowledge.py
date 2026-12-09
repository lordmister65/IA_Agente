"""Busca offline SQLite/FTS5 para o João. Sem dependências externas."""
import os, re, sqlite3, sys, unicodedata
from pathlib import Path

def db_path():
    root = os.environ.get("IA_ASSET_ROOT")
    if not root:
        root = str(Path(sys.executable).resolve().parent) if getattr(sys, "frozen", False) else str(Path(__file__).resolve().parent.parent)
    return Path(os.environ.get("IA_KNOWLEDGE_DB", str(Path(root) / "conhecimento" / "conhecimento_joao.db")))

def normalized(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.casefold()) if not unicodedata.combining(c))

def tokenize(s):
    words = re.findall(r"[^\W_]+", normalized(s))
    stop = set("qual quais que como porque por que quem onde quando o a os as de da do dos das em no na nos nas um uma eu me ele ela estou quero saber fale diga explique é foi sobre para pra entre".split())
    return list(dict.fromkeys(w for w in words if len(w)>1 and w not in stop))[:8]

class KnowledgeBase:
    def __init__(self, path=None):
        self.path = Path(path) if path else db_path()

    def available(self):
        return self.path.is_file()

    def search(self, question, limit=4):
        if not self.available():
            return []
        words = tokenize(question)
        if not words:
            return []
        query = " OR ".join('"' + w + '"' for w in words)
        try:
            with sqlite3.connect(str(self.path)) as db:
                db.row_factory=sqlite3.Row
                results=db.execute("""SELECT d.doc_id,d.title,d.discipline,d.subarea,
                  d.source_name,d.source_url,d.license,c.body,bm25(chunks_fts,5.0,1.0) score
                  FROM chunks_fts JOIN chunks c ON c.id=chunks_fts.rowid
                  JOIN documents d ON d.doc_id=c.doc_id
                  WHERE chunks_fts MATCH ? ORDER BY score LIMIT ?""",
                  (query,max(25,limit*12))).fetchall()
        except sqlite3.DatabaseError:
            return []
        ranked=[]
        for row in results:
            item=dict(row)
            haystack=normalized(item["title"]+" "+item["subarea"]+" "+item["body"])
            matched=sum(w in haystack for w in words)
            coverage=matched/len(words)
            if coverage < (0.5 if len(words)>2 else 1/len(words)):
                continue
            item["coverage"]=coverage
            ranked.append(item)
        ranked.sort(key=lambda d:(-d["coverage"],d["score"]))
        selected=[]
        for item in ranked:
            if sum(x["doc_id"]==item["doc_id"] for x in selected)>=2: continue
            selected.append(item)
            if len(selected)>=limit: break
        return selected

    def context(self, question, max_chars=2800, limit=4):
        hits=self.search(question,limit)
        blocks=[]
        used=[]
        for h in hits:
            header=f'[Fonte {len(used)+1}] {h["title"]} — {h["source_url"]}\n'
            left=max_chars-sum(len(s) for s in blocks)-len(header)
            if left<180: break
            blocks.append(header+h["body"][:min(1200,left)]+"\n")
            used.append(h)
        return "\n".join(blocks).strip(), used
