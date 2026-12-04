# Earlier experiments

Warm-up scripts from before the retrieval pipeline (local LLM calls, structured
extraction, embedding and Chroma probes). Kept for history; not part of the evaluation.

- `day2.py`, `day3.py`, `day4.py` need `pip install ollama` (not in `requirements.txt`)
  and the `llama3.2:3b` model pulled in Ollama.
- `day3.py` and `day4.py` read `passage*.txt` by relative path, so run them from inside
  this folder.
- `passage*.txt` are made-up example passages, not real patient or prescription data.
- `probe_embed.py` and `query_store.py` expect `data/chunks.json` and `chroma_store/`
  relative to the working directory, so they were run from the repo root.
