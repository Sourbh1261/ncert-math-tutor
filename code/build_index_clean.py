"""Rebuild the NCERT index with an extraction that PRESERVES the square-root sign and pi (new files only; chroma_db and chunks.jsonl stay untouched).

Why: the original index has no "√" and no "π" in any of its 727 chunks. In the NCERT PDFs
  * pi (and theta, the angle sign, the multiplication dot, ...) are Symbol-font characters that come out as private-use code points
    U+F0xx (e.g. U+F070 = pi); the old extractor turned pi into a plain letter 'p' ("pr2"), theta into 'q';
  * the square-root sign is NOT a text glyph at all: it is a small vector path (hook + overline) drawn next to the radicand, so no
    text extractor can return it. This script finds those paths with page.get_drawings() and inserts "√" in front of the radicand.
Everything else is the original pipeline (build_index.py: same normalisation, superscripts, 120-word windows with 30 overlap, ids
C10_MATH_CH<n>_c<index>, chunk_words from common.py).

  python build_index_clean.py --chunks-only                      # writes chunks_clean.jsonl and clean_index_report.md, no Ollama needed
  python build_index_clean.py --embed --db chroma_db_clean       # also embeds with all-minilm via Ollama (after the chunks were verified)
"""
import argparse, collections, json, os, re
import pymupdf
from build_index import normalize_text, convert_script_position
from common import chunk_words

PDFS = {1: "Ch1 Real Numbers.pdf", 2: "Ch2 Polynomials.pdf", 3: "Ch3 Pair of linear equations in two variables.pdf", 4: "Ch4 Quadratic Equations.pdf",
        5: "Ch5 Arithmetic Progressions.pdf", 6: "Ch6 Triangles.pdf", 7: "Ch7 Coordinare Geometry.pdf", 8: "CH8 Introduction To Trignometry.pdf",
        9: "Ch9 Some Applications Of Trignometry.pdf", 10: "Ch10 Circles.pdf", 11: "Ch11 Areas Related To Circles.pdf",
        12: "Ch12 Surface Areas And Volumes.pdf", 13: "Ch13 Statistics.pdf", 14: "Ch14 Probability.pdf"}

# Adobe Symbol font code (low byte of U+F0xx) -> Unicode
SYM = {0x20: " ", 0x21: "!", 0x28: "(", 0x29: ")", 0x2b: "+", 0x2c: ",", 0x2d: "−", 0x2e: ".", 0x2f: "/", 0x3a: ":", 0x3b: ";", 0x3c: "<", 0x3d: "=", 0x3e: ">",
       0xa3: "≤", 0xb3: "≥", 0xb0: "°", 0xb1: "±", 0xb4: "×", 0xb9: "≠", 0xd7: "·", 0xd0: "∠", 0xd6: "√", 0xa5: "∞", 0xe5: "∑", 0xd5: "∏",
       0xde: "⇒", 0xdb: "⇔", 0xae: "→", 0xac: "←", 0xba: "•", 0xb5: "∝", 0xbb: "≈", 0xb8: "÷", 0xd1: "∇", 0xc7: "∩", 0xc8: "∪", 0xce: "∈", 0xcc: "⊂",
       0xa2: "′", 0xb2: "″", 0xa8: "♦", 0x40: "≅", 0x5e: "⊥", 0x7c: "|", 0x7b: "{", 0x7d: "}", 0x5b: "[", 0x5d: "]",
       # big-bracket extension pieces: dropped
       0xe6: "", 0xe7: "", 0xe8: "", 0xf6: "", 0xf7: "", 0xf8: "", 0xe9: "", 0xea: "", 0xeb: "", 0xf9: "", 0xfa: "", 0xfb: ""}
GREEK_LOWER = dict(zip("abcdefghijklmnopqrstuvwxyz", "αβχδεφγηιϕκλμνοπθρστυϖωξψζ"))
GREEK_UPPER = {"D": "Δ", "F": "Φ", "G": "Γ", "L": "Λ", "P": "Π", "Q": "Θ", "S": "Σ", "W": "Ω", "A": "Α", "B": "Β", "E": "Ε", "X": "Ξ", "Y": "Ψ"}
UNMAPPED = collections.Counter()


def map_pua(text):
    out = []
    for ch in text:
        o = ord(ch)
        if 0xF020 <= o <= 0xF0FF:
            low = o & 0xFF
            if low in SYM: out.append(SYM[low]); continue
            c = chr(low)
            if c in GREEK_LOWER: out.append(GREEK_LOWER[c]); continue
            if c in GREEK_UPPER: out.append(GREEK_UPPER[c]); continue
            if c.isdigit(): out.append(c); continue
            UNMAPPED[hex(o)] += 1; out.append("")
        else:
            out.append(ch)
    return "".join(out)


def radicals(page):
    """Return radicand rectangles (x0, y0, x1, y1) for every vector square-root sign on the page.
    A root sign is a stroked path of >= 4 straight segments: hook, short down stroke, long up stroke, horizontal overline."""
    found = []
    for d in page.get_drawings():
        if d.get("type") != "s": continue
        its = [it for it in d["items"] if it[0] == "l"]
        if len(its) < 4 or len(its) != len(d["items"]): continue
        last, up, down = its[-1], its[-2], its[-3]
        (lx0, ly0), (lx1, ly1) = (last[1].x, last[1].y), (last[2].x, last[2].y)
        if abs(ly1 - ly0) > 0.4 or lx1 - lx0 < 2: continue                     # overline must be horizontal
        if not (up[1].y - up[2].y > 3.0 and abs(up[2].y - ly0) < 0.8): continue  # long stroke rises to the overline
        if not (down[2].y > down[1].y): continue                                  # preceded by a descending stroke
        found.append((lx0 - 0.5, ly0 - 0.5, lx1 + 0.5, d["rect"].y1 + 0.5))
    return found


def page_lines(page, stats):
    """Same line assembly as build_index.extract_page_lines, plus Symbol-font characters and root signs.
    Each vector root sign is inserted ONCE, as '√', in front of the first (reading-order) text span that lies under its overline.
    Radicands made of several separately placed pieces (distance formula etc.) are scrambled by the PDF's own layout; the sign still
    appears, but only single-token radicands (√2, √3, √7, ...) are guaranteed to sit next to their number."""
    rads = radicals(page)
    stats["radicals"] += len(rads)
    data = page.get_text("dict", sort=True)
    first = {}                                   # (block, line, span) -> number of root signs attached
    taken = set()
    for bi, block in enumerate(data.get("blocks", [])):
        if block.get("type") != 0: continue
        for li, line in enumerate(block.get("lines", [])):
            for si, s in enumerate(sorted([x for x in line.get("spans", []) if x.get("text")], key=lambda x: x["bbox"][0])):
                if not normalize_text(map_pua(s["text"])).strip(): continue
                cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
                for r, (x0, y0, x1, y1) in enumerate(rads):
                    if r not in taken and x0 <= cx <= x1 and y0 <= cy <= y1:
                        taken.add(r); first[(bi, li, si)] = first.get((bi, li, si), 0) + 1
    stats["inserted"] += len(taken)
    results = []
    for bi, block in enumerate(data.get("blocks", [])):
        if block.get("type") != 0: continue
        for li, line in enumerate(block.get("lines", [])):
            spans = sorted([x for x in line.get("spans", []) if x.get("text")], key=lambda x: x["bbox"][0])
            if not spans: continue
            pieces, prev_x1 = [], None
            for si, s in enumerate(spans):
                t = convert_script_position(normalize_text(map_pua(s["text"])), s.get("flags", 0))
                pre = "√" * first.get((bi, li, si), 0)
                if not t.strip() and not pre: continue
                x0, y0, x1, y1 = s["bbox"]
                if prev_x1 is not None and x0 - prev_x1 > max(1.5, (y1 - y0) * 0.10): pieces.append(" ")
                pieces.append(pre + t); prev_x1 = x1
            txt = "".join(pieces).strip()
            if txt: results.append((txt, page.number + 1))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunks-only", action="store_true")
    ap.add_argument("--embed", action="store_true")
    ap.add_argument("--db", default="chroma_db_clean")
    ap.add_argument("--collection", default="ncert")
    ap.add_argument("--embed-model", default="all-minilm:latest")
    a = ap.parse_args()
    rows, per = [], {}
    for n, fn in PDFS.items():
        stats = collections.Counter()
        doc = pymupdf.open(os.path.join("pdfs", fn)); words = []
        for page in doc:
            for txt, pg in page_lines(page, stats):
                words += [(w, pg) for w in txt.split()]
        doc.close()
        label = f"C10_MATH_CH{n}"
        for i, c in enumerate(chunk_words(words, size=120, overlap=30)):
            rows.append({"id": f"{label}_c{i:04d}", "text": c["text"], "book": label, "page_start": c["page_start"], "page_end": c["page_end"], "word_start": c["word_start"]})
        per[n] = (stats, len(words))
    with open("chunks_clean.jsonl", "w", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    old = [json.loads(l) for l in open("chunks.jsonl", encoding="utf-8")]
    oc, nc = collections.Counter(c["id"].split("_c")[0] for c in old), collections.Counter(r["id"].split("_c")[0] for r in rows)
    L = ["# Clean-index extraction report", "", "New files only: `chunks_clean.jsonl`" + (f", `{a.db}`" if a.embed else "") + ". The old `chroma_db` and `chunks.jsonl` are unchanged.", "",
         f"Unmapped private-use characters (dropped): {dict(UNMAPPED) or 'none'}", "",
         "| Ch | old chunks | new chunks | radical paths found | root signs inserted | old chunks with √ | new with √ | old with π | new with π | old with ∠ | new with ∠ |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in PDFS:
        lab = f"C10_MATH_CH{n}"
        o = [c["text"] for c in old if c["id"].startswith(lab + "_")]; w = [r["text"] for r in rows if r["id"].startswith(lab + "_")]
        s = per[n][0]
        L.append(f"| {n} | {oc[lab]} | {nc[lab]} | {s['radicals']} | {s['inserted']} | {sum('√' in t for t in o)} | {sum('√' in t for t in w)} | {sum('π' in t for t in o)} | {sum('π' in t for t in w)} | {sum('∠' in t for t in o)} | {sum('∠' in t for t in w)} |")
    L += ["", f"Totals: old {len(old)} chunks, new {len(rows)} chunks; new chunks with √: {sum('√' in r['text'] for r in rows)}, with π: {sum('π' in r['text'] for r in rows)}, with ∠: {sum('∠' in r['text'] for r in rows)}."]
    open("clean_index_report.md", "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
    if a.embed and not a.chunks_only:
        import chromadb
        from common import ollama_embed
        client = chromadb.PersistentClient(path=a.db)
        try: client.delete_collection(a.collection)
        except Exception: pass
        col = client.create_collection(a.collection, metadata={"hnsw:space": "cosine", "embed_model": a.embed_model, "chunk_size": 120, "overlap": 30, "extractor": "PyMuPDF dict + Symbol map + vector root signs"})
        import requests
        from common import OLLAMA_URL
        def emb_one(t):
            words = t.split()
            while True:
                r = requests.post(f"{OLLAMA_URL}/api/embed", json={"model": a.embed_model, "input": [" ".join(words)]}, timeout=600)
                if r.status_code == 200: return r.json()["embeddings"][0], len(words)
                if "context length" not in r.text: r.raise_for_status()
                words = words[:int(len(words) * 0.9)]
        emb, truncated = [], []
        for r in rows:   # one text at a time; a text longer than the embedding model's context is embedded from its first words only (stored text stays whole)
            e, nw = emb_one(r["text"]); emb.append(e)
            if nw < len(r["text"].split()): truncated.append((r["id"], nw, len(r["text"].split())))
        print("chunks embedded from a shortened text (id, words used, words in chunk):", truncated)
        open("clean_index_report.md", "a", encoding="utf-8").write("\n\nEmbedding: chunks embedded from a shortened text because they exceed the all-minilm context (stored text unchanged): " + (str(truncated) if truncated else "none") + ".")
        for s in range(0, len(rows), 500):
            part = rows[s:s + 500]
            col.add(ids=[r["id"] for r in part], documents=[r["text"] for r in part], embeddings=emb[s:s + 500],
                    metadatas=[{"book": r["book"], "page_start": r["page_start"], "page_end": r["page_end"], "word_start": r["word_start"]} for r in part])
        print("embedded", len(rows), "chunks into", a.db)


if __name__ == "__main__":
    main()
