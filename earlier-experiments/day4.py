import json, re, glob
import ollama

SCHEMA = {
    "type": "object",
    "properties": {
        "drug": {"type": "string"},
        "dose": {"type": "string"},
        "warnings": {"type": "array", "items": {"type": "string"}},
        "contraindications": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["drug", "dose", "warnings", "contraindications"],
}

def extract(text):
    resp = ollama.chat(model="llama3.2:3b",
        messages=[{"role": "user", "content":
            "Extract the drug information from this passage. "
            "Use only what the passage states.\n\n" + text}],
        format=SCHEMA, options={"temperature": 0, "seed": 123})
    return json.loads(resp["message"]["content"])

def validate(d):
    problems = []
    for f in ("drug", "dose", "warnings", "contraindications"):
        if f not in d or not d[f]:
            problems.append("missing/empty: " + f)
    if isinstance(d.get("drug"), str) and re.search(r"\d+\s*(mg|mcg|g|ml|%)", d["drug"], re.I):
        problems.append("boundary: drug field contains a strength")
    return problems

base = open("passage.txt").read()
outs = [json.dumps(extract(base), sort_keys=True) for _ in range(5)]
print("Stability check:", "IDENTICAL x5" if len(set(outs)) == 1 else "DRIFT DETECTED")

for path in sorted(glob.glob("passage*.txt")):
    d = extract(open(path).read())
    print("\n==", path, "==")
    print(json.dumps(d, indent=2))
    p = validate(d)
    print("VALIDATION:", "PASS" if not p else "REJECTED - " + "; ".join(p))
