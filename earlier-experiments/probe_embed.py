import json, requests
chunks = json.load(open("data/chunks.json", encoding="utf-8"))
for i, c in enumerate(chunks):
    if c["chars"] > 5000:
        r = requests.post("http://localhost:11434/api/embeddings",
                          json={"model": "nomic-embed-text",
                                "prompt": c.get("embed_text") or c["text"]}, timeout=120)
        print(i, c["chars"], c["section"], "->", r.status_code)