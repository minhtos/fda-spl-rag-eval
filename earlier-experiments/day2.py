import ollama

# Part 1 — plain call, same question as Day 1 (CLI vs API comparison)
resp = ollama.chat(model="llama3.2:3b", messages=[
    {"role": "user", "content": "In one sentence, what does a boxed warning on a drug label mean?"}
])
print(resp["message"]["content"])

# Part 2 — structured prompt: a role + a hard output constraint, run 3 times
prompt = """You are a clinical pharmacist explaining drug safety to a colleague.
Answer in exactly two bullet points: what a boxed warning on a drug label means."""

for i in range(1, 4):
    r = ollama.chat(model="llama3.2:3b", messages=[{"role": "user", "content": prompt}])
    print(f"\n--- Run {i} ---")
    print(r["message"]["content"])
