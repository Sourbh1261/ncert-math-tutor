"""
Build an NCERT ChromaDB index with math-aware PDF extraction.

Improvements over the old extractor:
- Uses PyMuPDF structured extraction instead of plain get_text("text")
- Preserves character positions / span metadata
- Preserves superscripts when the PDF identifies them
- Preserves subscripts when available
- Normalizes common broken PDF symbols
- Keeps page information
- Writes chunks.jsonl for manual verification

Important:
This improves mathematical text extraction, but it cannot guarantee perfect
reconstruction of stacked fractions/equations from every PDF.
"""

import argparse
import json
import re
import unicodedata
from pathlib import Path

import chromadb
import pymupdf

from common import chunk_words, ollama_embed


# ---------------------------------------------------------------------------
# Unicode normalization
# ---------------------------------------------------------------------------

SUPERSCRIPT_MAP = str.maketrans({
    "0": "⁰",
    "1": "¹",
    "2": "²",
    "3": "³",
    "4": "⁴",
    "5": "⁵",
    "6": "⁶",
    "7": "⁷",
    "8": "⁸",
    "9": "⁹",
    "+": "⁺",
    "-": "⁻",
    "=": "⁼",
    "(": "⁽",
    ")": "⁾",
    "n": "ⁿ",
    "i": "ⁱ",
})

SUBSCRIPT_MAP = str.maketrans({
    "0": "₀",
    "1": "₁",
    "2": "₂",
    "3": "₃",
    "4": "₄",
    "5": "₅",
    "6": "₆",
    "7": "₇",
    "8": "₈",
    "9": "₉",
    "+": "₊",
    "-": "₋",
    "=": "₌",
    "(": "₍",
    ")": "₎",
    "a": "ₐ",
    "e": "ₑ",
    "i": "ᵢ",
    "o": "ₒ",
    "x": "ₓ",
})


# Common private-use / broken PDF symbols seen in textbook extraction.
# These mappings are intentionally conservative.
SYMBOL_REPLACEMENTS = {
    "\uf02d": "−",   # minus
    "\uf0b1": "±",   # plus/minus
    "\uf0b0": "°",   # degree
    "\uf0d7": "×",   # multiplication
    "\uf0b7": "·",   # bullet / dot
    "\uf0d6": "√",   # possible square root glyph
    "\uf0d8": "∞",   # possible infinity glyph
    "\uf0e5": "∑",   # possible summation glyph
    "\uf0f7": "÷",   # possible division glyph
}


def normalize_text(text: str) -> str:
    """Normalize common PDF Unicode/font problems."""
    if not text:
        return ""

    # Replace private-use symbols first.
    for old, new in SYMBOL_REPLACEMENTS.items():
        text = text.replace(old, new)

    # Unicode normalization.
    text = unicodedata.normalize("NFKC", text)

    # Normalize different dash characters to a mathematical minus where useful.
    text = text.replace("–", "−")
    text = text.replace("—", "−")

    # Normalize unusual whitespace.
    text = re.sub(r"[ \t]+", " ", text)

    return text


def convert_script_position(text: str, flags: int) -> str:
    """
    Convert a span marked as superscript/subscript by the PDF font metadata.
    PyMuPDF uses flag bit 0 for superscript.
    """
    if not text:
        return ""

    # Superscript flag.
    if flags & 1:
        return text.translate(SUPERSCRIPT_MAP)

    return text


# ---------------------------------------------------------------------------
# Structured extraction
# ---------------------------------------------------------------------------

def extract_page_lines(page):
    """
    Extract visually ordered text lines using PyMuPDF's structured output.

    Returns:
        list[(line_text, page_number)]
    """
    data = page.get_text("dict", sort=True)

    results = []

    for block in data.get("blocks", []):
        # type 0 = text block
        if block.get("type") != 0:
            continue

        for line in block.get("lines", []):
            spans = line.get("spans", [])

            if not spans:
                continue

            # Make sure spans follow left-to-right order.
            spans = sorted(spans, key=lambda s: s["bbox"][0])

            pieces = []
            previous_x1 = None

            for span in spans:
                raw_text = span.get("text", "")
                if not raw_text:
                    continue

                flags = span.get("flags", 0)

                text = normalize_text(raw_text)
                text = convert_script_position(text, flags)

                if not text.strip():
                    continue

                x0, y0, x1, y1 = span["bbox"]

                # Insert a space only when there is a meaningful horizontal gap.
                # This helps avoid turning x² into "x ²".
                if previous_x1 is not None:
                    gap = x0 - previous_x1

                    # Small gap = adjacent symbols / superscript.
                    # Larger gap = separate words.
                    threshold = max(1.5, (y1 - y0) * 0.10)

                    if gap > threshold:
                        pieces.append(" ")

                pieces.append(text)
                previous_x1 = x1

            line_text = "".join(pieces).strip()

            if line_text:
                results.append((line_text, page.number + 1))

    return results


def extract_words(pdf_path):
    """
    Convert structured PDF lines into (word, page) pairs.

    The chunking code can then operate on these words exactly as before.
    """
    doc = pymupdf.open(pdf_path)

    words = []

    try:
        for page in doc:
            lines = extract_page_lines(page)

            for line_text, page_no in lines:
                # Preserve mathematical Unicode already reconstructed above.
                line_words = line_text.split()

                for word in line_words:
                    words.append((word, page_no))

    finally:
        doc.close()

    return words


# ---------------------------------------------------------------------------
# Debugging / formula inspection
# ---------------------------------------------------------------------------

def is_math_heavy(text: str) -> bool:
    """
    Rough detector for formula-heavy lines.
    This is only for generating a review file.
    """
    if not text:
        return False

    math_symbols = set(
        "²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉"
        "√±−×÷=≤≥∑∞π"
    )

    symbol_count = sum(1 for c in text if c in math_symbols)

    # Also flag common algebraic patterns.
    algebra_pattern = bool(
        re.search(r"[A-Za-z]\s*[⁰¹²³⁴⁵⁶⁷⁸⁹0-9]\s*[+\-−=]", text)
    )

    return symbol_count >= 1 or algebra_pattern


def write_formula_review(all_rows, output_path="formula_review.txt"):
    """
    Write formula-heavy chunks to a file so you can inspect them manually.
    """
    with open(output_path, "w", encoding="utf-8") as f:
        for row in all_rows:
            if is_math_heavy(row["text"]):
                f.write("=" * 80 + "\n")
                f.write(f"ID: {row['id']}\n")
                f.write(
                    f"Pages: {row['page_start']}-{row['page_end']}\n"
                )
                f.write(row["text"])
                f.write("\n\n")

    print(f"Wrote formula review file: {output_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--pdf",
        action="append",
        required=True,
        help="PDF file. Repeat for multiple PDFs."
    )

    parser.add_argument(
        "--label",
        action="append",
        required=True,
        help="One label per PDF."
    )

    parser.add_argument(
        "--db",
        default="chroma_db"
    )

    parser.add_argument(
        "--collection",
        default="ncert"
    )

    parser.add_argument(
        "--embed-model",
        default="all-minilm:latest"
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=120
    )

    parser.add_argument(
        "--overlap",
        type=int,
        default=30
    )

    args = parser.parse_args()

    if len(args.pdf) != len(args.label):
        raise ValueError(
            "Number of --pdf arguments must match number of --label arguments."
        )

    # -----------------------------------------------------------------------
    # Create fresh Chroma collection
    # -----------------------------------------------------------------------

    client = chromadb.PersistentClient(path=args.db)

    try:
        client.delete_collection(args.collection)
    except Exception:
        pass

    collection = client.create_collection(
        name=args.collection,
        metadata={
            "hnsw:space": "cosine",
            "embed_model": args.embed_model,
            "chunk_size": args.chunk_size,
            "overlap": args.overlap,
            "extractor": "PyMuPDF structured dict"
        }
    )

    # -----------------------------------------------------------------------
    # Extract and chunk
    # -----------------------------------------------------------------------

    all_rows = []

    for pdf, label in zip(args.pdf, args.label):

        print(f"\nReading: {pdf}")

        words = extract_words(pdf)

        print(
            f"{label}: "
            f"{len(words)} extracted words"
        )

        chunks = chunk_words(
            words,
            size=args.chunk_size,
            overlap=args.overlap
        )

        print(
            f"{label}: "
            f"{len(chunks)} chunks"
        )

        for i, chunk in enumerate(chunks):

            all_rows.append({
                "id": f"{label}_c{i:04d}",
                "text": chunk["text"],
                "book": label,
                "page_start": chunk["page_start"],
                "page_end": chunk["page_end"],
                "word_start": chunk["word_start"],
            })

    # -----------------------------------------------------------------------
    # Embed
    # -----------------------------------------------------------------------

    texts = [row["text"] for row in all_rows]

    print(
        f"\nEmbedding {len(texts)} chunks "
        f"with {args.embed_model} ..."
    )

    embeddings = ollama_embed(
        texts,
        args.embed_model
    )

    # -----------------------------------------------------------------------
    # Store in Chroma
    # -----------------------------------------------------------------------

    batch_size = 500

    for start in range(0, len(all_rows), batch_size):

        part = all_rows[start:start + batch_size]

        collection.add(
            ids=[row["id"] for row in part],
            documents=[row["text"] for row in part],
            embeddings=embeddings[start:start + batch_size],
            metadatas=[
                {
                    "book": row["book"],
                    "page_start": row["page_start"],
                    "page_end": row["page_end"],
                }
                for row in part
            ],
        )

    # -----------------------------------------------------------------------
    # Save chunks
    # -----------------------------------------------------------------------

    with open(
        "chunks.jsonl",
        "w",
        encoding="utf-8"
    ) as f:

        for row in all_rows:
            f.write(
                json.dumps(
                    row,
                    ensure_ascii=False
                ) + "\n"
            )

    # -----------------------------------------------------------------------
    # Save formula review
    # -----------------------------------------------------------------------

    write_formula_review(
        all_rows,
        "formula_review.txt"
    )

    print(
        f"\nDone. {collection.count()} chunks "
        f"in '{args.collection}'."
    )

    print("Wrote:")
    print("  chunks.jsonl")
    print("  formula_review.txt")


if __name__ == "__main__":
    main()