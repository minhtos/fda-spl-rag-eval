import json
from defusedxml import ElementTree as ET   # pip install defusedxml

NS = {"h": "urn:hl7-org:v3"}
RXCUI_TIRZEPATIDE = "2601723"
DRUG = "Mounjaro (tirzepatide)"
BOXED = {"34066-1": "Boxed Warning"}

tree = ET.parse("data/mounjaro-spl.xml")
root = tree.getroot()

chunks = []


def flatten(el):
    buf = []

    def rec(e):
        tag = e.tag.split("}")[-1]
        if tag == "table":
            buf.append("\n")
            cap = e.find("h:caption", NS)
            if cap is not None:
                buf.append(" ".join("".join(cap.itertext()).split()) + "\n")
            for tr in e.iter(f"{{{NS['h']}}}tr"):
                cells = [" ".join("".join(c.itertext()).split()) for c in tr]
                buf.append(" | ".join(cells) + "\n")
            return
        if e.text:
            buf.append(e.text)
        for ch in e:
            rec(ch)
            if ch.tail:
                buf.append(ch.tail)
        if tag in ("paragraph", "item", "caption"):
            buf.append("\n")

    rec(el)
    lines = [" ".join(l.split()) for l in "".join(buf).split("\n")]
    return "\n".join(l for l in lines if l)


def walk(section, parent_title=""):
    code_el = section.find("h:code", NS)
    loinc = code_el.get("code") if code_el is not None else ""
    label = f"{BOXED[loinc]}: " if loinc in BOXED else ""
    title_el = section.find("h:title", NS)
    title = "".join(title_el.itertext()).strip() if title_el is not None else "(no title)"
    full_title = f"{parent_title} > {title}" if parent_title else title

    text_el = section.find("h:text", NS)
    text = flatten(text_el) if text_el is not None else ""
    
    if text:
        chunks.append({
            "section": full_title,
            "loinc": loinc,
            "rxcui": RXCUI_TIRZEPATIDE,
            "chars": len(text),
            "text": text,
            "embed_text": f"{DRUG} > {label}{full_title}\n{text}",
        })

    for sub in section.findall("h:component/h:section", NS):
        walk(sub, full_title)


body = root.find(".//h:structuredBody", NS)
for comp in body.findall("h:component", NS):
    sec = comp.find("h:section", NS)
    if sec is not None:
        walk(sec)

with open("data/chunks.json", "w", encoding="utf-8") as f:
    json.dump(chunks, f, indent=2)

for c in chunks:
    print(f"{c['loinc']:>10}  {c['chars']:>7,}  {c['section']}")
print(f"\n{len(chunks)} chunks -> data/chunks.json")