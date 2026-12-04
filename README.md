# fda-spl-rag-eval

A small, retrieval-only RAG evaluation on one FDA drug label: the DailyMed Structured
Product Labeling (SPL) for **Mounjaro (tirzepatide, RxCUI 2601723)**.

Pipeline:

```
SPL XML sections -> chunks -> Ollama nomic-embed-text -> Chroma (cosine) -> top-3
```

There is no generation step. The project measures only whether the right label section
is retrieved.

## Source

| | |
|---|---|
| DailyMed set ID | `d2d7da5d-ad07-4228-955f-cf7e355c8cc0` |
| Current label (`data/mounjaro-spl.xml`) | version 41, effective 2026-11-16 |
| Earlier label (`data/mounjaro-spl_2023-v11.xml`) | version 11, effective 2023-09-22 |

The XML files are the manufacturer's FDA-submitted labeling, obtained from
[DailyMed](https://dailymed.nlm.nih.gov/dailymed/) (U.S. National Library of Medicine).
Values are read from `setId`, `versionNumber` and `effectiveTime` in the XML files.
The index is a snapshot of one label version; it does not track later DailyMed updates.
The 2023 file is kept only to reproduce the label-update rows below.

## Evaluation

A small hand-built set of 13 questions (in `query_chunks.py`). Each question has a list of
acceptable fragments; a retrieved chunk counts as correct if any fragment is a substring
of its section path or its chunk text.

- **hit@1**: a correct chunk is ranked first.
- **hit@3**: a correct chunk is in the top 3.

This is a small set for tracking my own changes, not a benchmark.

## Experiments

| Setup | Label | Qs | hit@1 | hit@3 | Kept |
|---|---|---|---|---|---|
| Strict key, L2 distance | 2023 v11 | 12 | 8 | 11 | baseline |
| Revised key, L2 | 2023 v11 | 12 | 9 | 12 | key revision 1 |
| Cosine distance | 2023 v11 | 12 | 10 | 12 | yes |
| + nomic task prefixes | 2023 v11 | 12 | 10 | 11 | no (hurt hit@3) |
| + "Boxed Warning" label in embed text | 2023 v11 | 12 | 11 | 12 | yes |
| New label, old keys | 2026 v41 | 12 | 8 | 9 | n/a |
| New label, keys updated | 2026 v41 | 12 | 11 | 12 | key revision 2 |
| + NAION held-out question | 2026 v41 | 13 | 11 | 13 | yes |
| + exclude package-label chunks (105 chunks) | 2026 v41 | 13 | 11 | 13 | yes, identical distances |
| + name untitled chunks from first line | 2026 v41 | 13 | 10 | 13 | no (Section 17 "Pregnancy" outranked 8.1) |

## Findings

- **Cosine distance helped.** Switching Chroma from L2 to cosine moved hit@1 from 9 to 10
  with the same key.
- **Embedding task prefixes did not help.** Adding nomic-embed-text's recommended task
  prefixes left hit@1 unchanged and dropped hit@3, so they were removed.
- **The "Boxed Warning" label fixed a vocabulary gap, but it is tuned on the test set.**
  The boxed-warning section's title never says "boxed warning", so the question missed.
  Adding the label to the embedded text fixed it (hit@1 11/12), but I chose this fix after
  seeing that question fail.
- **A label update broke the answer key far more than retrieval.** On the 2026 label,
  hit@3 fell to 9/12 mainly because sections were renamed and the old key fragments no
  longer matched. Updating the key (revision 2) restored hit@1 11/12, hit@3 12/12.
- **Hub chunks outrank detail chunks.** Broad chunks such as Section 17 (Patient
  Counseling) and the Medication Guide mention many topics and often rank above the
  specific section that holds the detail.
- **The NAION held-out question hits at rank 2.** It ranks behind an untitled Section 17
  chunk whose entire text is the heading "Diabetic Retinopathy Complications in Patients
  with a History of Diabetic Retinopathy". I left this alone on purpose so the held-out
  question stays held out.
- **Excluding package-label chunks only shrinks the store.** The 24 package-label chunks
  (LOINC 51945-4) were dropped from the index. Scores and distances were identical.
- **Naming untitled chunks from their first line hurt.** It gave Section 17 counseling
  chunks real titles, which made them outrank the specific section on the pregnancy
  question (hit@1 11 → 10), so I reverted it.

## Disclosures

- **Two answer-key revisions.** Revision 1 relaxed the acceptable fragments on the
  2023 label after seeing results. Revision 2 updated fragments after the 2026 label renamed sections. Both were made
  after seeing results.
- **Boxed Warning fix.** Chosen after a seen question failed (see Findings), so the hit@1 11/12
  on that row is optimistic.
- **Truncation.** Two chunks (the Medication Guide and the KwikPen Instructions for Use)
  exceed the embedding model's input limit and are embedded from their first 6,000
  characters only. They are flagged with `truncated: true` in Chroma metadata.
- **Held-out question.** The 13th question (vision loss / NAION, Section 5.9) was added
  after the other 12 and was not used to choose any change. Two later experiments
  (package-label exclusion, first-line titles) were also scored on it. Neither improved it.

## Limitations

- 13 questions, one drug label. Numbers move by whole questions and do not generalize.
- **Substring matching.** A fragment can match chunk text, not just the section path,
  so a chunk that only mentions the target could count as a hit. A read-only check of
  the final setup found 12/13 hits matched on the section path; the one text-only match
  ("miss a dose") is a Section 17 counseling chunk that does contain the missed-dose
  instructions, not a cross-reference.
- **Keys depend on section titles.** A label update can break the evaluation without
  changing retrieval, as happened with the 2026 label.
- **Snapshot.** The index reflects label v41 only.
- **No generation or faithfulness evaluation yet.** Retrieval quality only.
- **The scripts reproduce only the final setup**: cosine distance, "Boxed Warning" label
  in the embed text, package-label chunks excluded, current 13-question key. Earlier
  table rows come from logged runs of earlier script versions, not from the current code.
- **Hard-coded input path.** `chunk_spl.py` reads `data/mounjaro-spl.xml`; to run against
  the 2023 label you must edit that path.
- **Truncation rule.** `embed_chunks.py` truncates only when Ollama returns HTTP 500 and
  the text is over 6,000 characters, so any other 500 error on a long chunk would also be
  silently truncated.
- **Progress counter.** `embed_chunks.py` counts skipped package-label chunks in its
  progress output, so the printed progress overstates chunks embedded (the final
  collection count is correct).

## How to run

1. Install [Ollama](https://ollama.com) and pull the embedding model:
   ```
   ollama pull nomic-embed-text
   ```
2. Create a virtual environment and install dependencies:
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows; use source .venv/bin/activate elsewhere
   pip install -r requirements.txt
   ```
3. Run from the repo root, with Ollama running:
   ```
   python chunk_spl.py       # data/mounjaro-spl.xml -> data/chunks.json
   python embed_chunks.py    # data/chunks.json -> chroma_store/ (rebuilds the collection)
   python query_chunks.py    # runs the 13-question evaluation, prints hit@1 / hit@3
   python query_chunks.py "your question here"   # ad-hoc top-3 search
   ```

`earlier-experiments/` holds warm-up scripts from before this pipeline; see its README.

## License

The code in this repository is released under the MIT License (see LICENSE).
The DailyMed label files in data/ are the manufacturer's FDA-submitted labeling,
obtained from DailyMed; they are included for reproducibility and are not covered
by this license.

## Disclaimer

Not medical advice. This is an educational project; consult the official label and a
healthcare professional for any clinical question.
