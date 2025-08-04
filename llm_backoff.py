import numpy as np, requests, pathlib, yaml, tiktoken
from bs4 import BeautifulSoup
from sentence_transformers import SentenceTransformer
from sec_fetcher import fetch_10k
from pathlib import Path
CFG   = yaml.safe_load(open("config.yml"))
EMB   = SentenceTransformer(CFG["embedding_model"])
ENC   = tiktoken.get_encoding("cl100k_base")
URL   = CFG["ollama_url"]
MODEL = CFG["ollama_model"]

def _chunks(html:str, cap:int=400):
    soup = BeautifulSoup(html,"lxml")
    paras=[p.get_text(" ",strip=True) for p in soup.find_all("p")]
    out,buf=[],[]
    for p in paras:
        if len(ENC.encode(" ".join(buf+[p])))>cap:
            out.append(" ".join(buf)); buf=[p]
        else: buf.append(p)
    if buf: out.append(" ".join(buf))
    return out

def _ollama_chat(messages:list[dict])->str:
    r=requests.post(URL,json={"model":MODEL,"messages":messages,"stream":False})
    r.raise_for_status()
    return r.json()["message"]["content"]

def answer_llm(q: str, year: int) -> str:
    html_path = fetch_10k(year)              # may return str or Path
    if isinstance(html_path, str):           # ← NEW  (handles old return type)
        html_path = Path(html_path)
    html = html_path.read_text() 
    ch  = _chunks(html)
    qv  = EMB.encode(q)
    sims = [(i, np.dot(qv, EMB.encode(c)) /
                (np.linalg.norm(qv) * np.linalg.norm(EMB.encode(c)) + 1e-9))
            for i, c in enumerate(ch)]
    top = sorted(sims, key=lambda x: -x[1])[:6]

    ctx = "\n\n".join(f"<doc id='{i}'> {ch[i]} </doc>" for i, _ in top)

    msgs = [
        {"role": "system",
         "content": ("You are an accurate SEC assistant. "
                     "Answer strictly from the <doc> blocks. "
                     "Always cite the doc id.")},
        {"role": "assistant", "content": ctx},
        {"role": "user",      "content": q},
    ]
    return _ollama_chat(msgs)
