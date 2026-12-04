import sys
import requests
import chromadb

OLLAMA = "http://localhost:11434/api/embeddings"
MODEL = "nomic-embed-text"
QUERY_PREFIX = ""
K = 3

def embed(text):
    r = requests.post(OLLAMA, json={"model": MODEL, "prompt": text}, timeout=120)
    r.raise_for_status()
    return r.json()["embedding"]

col = chromadb.PersistentClient(path="chroma_store").get_collection("mounjaro_label")

def search(question, k=K):
    res = col.query(query_embeddings=[embed(QUERY_PREFIX + question)], n_results=k)
    return list(zip(res["metadatas"][0], res["distances"][0], res["documents"][0]))

# (question, acceptable section fragments). YOU are the answer key: check these.
TESTS = [
    ("What is the starting dose of Mounjaro?", ["2.1 Recommended Dosage"]),
    ("What is the maximum weekly dose?", ["2.1 Recommended Dosage"]),
    ("What should a patient do if they miss a dose?", ["2.1 Dosage", "Missed Doses"]),
    ("Who should not use Mounjaro?", ["4 CONTRAINDICATIONS"]),
    ("What is the boxed warning?", ["WARNING: RISK OF THYROID"]),
    ("Does it interact with birth control pills?", ["7.2 Oral Medications"]),
    ("Can Mounjaro cause pancreatitis?", ["5.2 Acute Pancreatitis"]),
    ("Does the dose change in kidney impairment?", ["8.6 Renal", "5.5 Acute Kidney"]),
    ("What are the most common side effects?", ["6.1 Clinical Trials"]),
    ("Is it safe during pregnancy?", ["8.1 Pregnancy"]),
    ("How should Mounjaro be stored?", ["16.2 Storage"]),
    ("Risk of low blood sugar with insulin?", ["5.3 Hypoglycemia", "7.1 Concomitant"]),
    ("Does Mounjaro carry a vision-loss warning?", ["5.9"]),
]

def run_tests():
    hit1 = hit3 = 0
    for q, expected in TESTS:
        results = search(q)
        rank = next((i + 1 for i, (m, _, doc) in enumerate(results)
                if any(e in m["section"] or e in doc for e in expected)), None)
        hit1 += rank == 1
        hit3 += rank is not None
        print(f"{'HIT ' + str(rank) if rank else 'MISS':6} {q}")
        if rank != 1:
            for m, d, _ in results:
                print(f"         {d:.3f}  {m['section']}")
    print(f"\nhit@1: {hit1}/{len(TESTS)}   hit@3: {hit3}/{len(TESTS)}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for m, d, doc in search(" ".join(sys.argv[1:])):
            print(f"\n[{d:.3f}] {m['section']}  (LOINC {m['loinc']})\n{doc[:300]}...")
    else:
        run_tests()