import json
import ollama

passage = open("passage.txt").read()

schema = {
    "type": "object",
    "properties": {
        "drug": {"type": "string"},
        "strength": {"type": "string"},
        "route": {"type": "string"},
        "frequency": {"type": "string"},
        "warnings": {"type": "array", "items": {"type": "string"}},
        "contraindications": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["drug", "strength", "route", "frequency", "warnings", "contraindications"],
}

resp = ollama.chat(
    model="llama3.2:3b",
    messages=[{"role": "user", "content":
        "Extract the drug information from this passage. "
        "Use only what the passage states.\n\n" + passage}],
    format=schema,
    options={"temperature": 0, "seed": 42},
)
data = json.loads(resp["message"]["content"])
print(json.dumps(data, indent=2))
