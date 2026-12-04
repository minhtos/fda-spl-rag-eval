import requests
import chromadb

def embed(text):
    r = requests.post("http://localhost:11434/api/embeddings",
                      json={"model": "nomic-embed-text", "prompt": text}, timeout=120)
    r.raise_for_status()
    return r.json()["embedding"]

client = chromadb.PersistentClient(path="chroma_store")
col = client.get_collection("mounjaro_label")
print("chunks in store:", col.count())

QUESTIONS = [
    "What should be monitored in renal impairment?",
    "Can this be used in pregnancy?",
    "What interacts with this drug?",
]

for q in QUESTIONS:
    res = col.query(query_embeddings=[embed(q)], n_results=3)
    print(f"\nQ: {q}")
    for meta, dist, doc in zip(res["metadatas"][0], res["distances"][0], res["documents"][0]):
        print(f"  {dist:.3f}  {meta['section']}")
        print(f"         {doc[:120]}...")