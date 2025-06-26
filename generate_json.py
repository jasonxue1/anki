"""
Parse PDF → cards_dict  (same JSON schema as before, just faster).
"""

from __future__ import annotations

from pathlib import Path
from collections import defaultdict
import re
import json

import pdfplumber  # pip install pdfplumber
from tqdm import tqdm  # pip install tqdm

# ========= 配置 =========
PDF_PATH = Path("input.pdf")  # 改为你的 PDF 路径
# ========================

# —— pre-compile once, reuse everywhere ————————————————
BRK_PAT = re.compile(r"\[([一-龥]+?)\]")


def CLEAN(s):
    return s.replace("\n", "").strip() if s else ""


def _iter_rows(pdf_path: Path):
    rows = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in tqdm(pdf.pages, desc="解析PDF", unit="页"):
            for tbl in page.extract_tables():
                if not tbl:
                    continue
                # 如果首列是“序”，跳过表头
                start = 1 if CLEAN(tbl[0][0]) == "序" else 0
                for row in tbl[start:]:
                    if len(row) < 5:
                        row.extend([None] * (5 - len(row)))
                    rows.append(row[:5])  # exactly five cols
    return rows


def parse_cards(pdf_path: Path) -> dict[str, list[list[str]]]:
    """
    Return cards_dict that maps 003哀 → [[front, back], …]
    """
    cards: dict[str, list[list[str]]] = defaultdict(list)
    tag_of: dict[str, str] = {}  # word → tag
    buf_meaning: str | None = None  # 当前词义
    buf_examples: list[str] = []  # 累积的例句行

    def flush(example: str, word: str):
        """push one complete card into dict"""
        tag = tag_of.setdefault(word, f"{len(tag_of) + 1:03d}{word}")
        cards[tag].append([example, buf_meaning or ""])

    for _, _, _, meaning_cell, example_cell in _iter_rows(pdf_path):
        meaning = CLEAN(meaning_cell)
        example = CLEAN(example_cell)

        if meaning:  # 新词义 → reset buffers
            buf_meaning = meaning
            buf_examples.clear()
        if example:
            buf_examples.append(example)

        joined = "".join(buf_examples)
        m = BRK_PAT.search(joined)
        if m:  # 完整例句已拿到目标字
            flush(joined, m.group(1))
            buf_meaning = None  # clear for next block
            buf_examples.clear()

    return cards


# --------------------------- CLI entry -------------------------------
if __name__ == "__main__":
    result = parse_cards(PDF_PATH)
    out = Path("output.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), "utf-8")
    print(f"✓ Saved {sum(len(v) for v in result.values())} cards -> {out}")
