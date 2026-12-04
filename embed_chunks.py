import json
import requests
import chromadb

OLLAMA = "http://localhost:11434/api/embeddings"
MODEL = "nomic-embed-text"

def embed(text):
    r = requests.post(OLLAMA, json={"model": MODEL, "prompt": text}, timeout=120)
    truncated = False
    if r.status_code == 500 and len(text) > 6000:
        print(f"  oversize ({len(text)} chars) - embedding first 6000 chars")
        r = requests.post(OLLAMA, json={"model": MODEL, "prompt": text[:6000]}, timeout=120)
        truncated = True
    r.raise_for_status()
    return r.json()["embedding"], truncated

chunks = json.load(open("data/chunks.json", encoding="utf-8"))
print(f"{len(chunks)} chunks loaded")

client = chromadb.PersistentClient(path="chroma_store")
try:
    client.delete_collection("mounjaro_label")
except Exception:
    pass
col = client.create_collection("mounjaro_label", metadata={"hnsw:space": "cosine"})

for i, c in enumerate(chunks):
    if c["loinc"] == "51945-4":
        continue
    vec, trunc = embed(c.get("embed_text") or c["text"])
    col.add(
        ids=[f"chunk_{i:03d}"],
        embeddings=[vec],
        documents=[c["text"]],
        metadatas=[{"section": c["section"], "loinc": c["loinc"], "rxcui": c["rxcui"], "truncated": trunc}],
    )
    if (i + 1) % 20 == 0:
        print(f"{i + 1}/{len(chunks)} embedded")

print("collection count:", col.count())