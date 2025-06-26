"""
从《高考文言文实词 300（含 16 虚词）》PDF 解析：
  • word_tag_map : dict[str, str]   —  “字” ➜ “三位序号+字” 标签（顺序按首次出现）
  • cards        : list[list[str]]  —  [[front, back], ...] (无标签)
依赖：pdfplumber  (pip install pdfplumber)
"""

from pathlib import Path
import re
import pdfplumber
from tqdm import tqdm
import csv

# ========= 配置 =========
PDF_PATH = Path("input.pdf")  # 改为你的 PDF 路径
HIGHLIGHT = "<span style='color:red'>{}</span>"  # 关键字高亮 HTML
# ========================


def clean(text: str | None) -> str:
    """去掉换行和两侧空白"""
    return text.replace("\n", "").strip() if text else ""


# -----------------------------------------------------------------------
# ★★ 重新实现 parse_cards — 仅依赖方括号提取字，并按出现顺序编号 ★★
# -----------------------------------------------------------------------
def parse_cards(pdf_path: Path):
    """
    遍历 PDF 表格，生成：
      • cards         : [[front, back], ...]
      • word_tag_map  : {字: "三位序号+字"}  （序号按“字”首次出现顺序递增）
    front : 例句，首个 [字] → <span style='color:red'>字</span>（保留其他方括号）
    back  : 词义
    """
    cards: list[list[str]] = []
    word_tag_map: dict[str, str] = {}

    # 捕获 [字]  —— 允许 1-n 个汉字，但通常只有 1 个
    brk_pat = re.compile(r"\[([一-龥]+?)\]")

    # 缓冲区，用于合并被拆行的内容
    buf_meaning: str | None = None
    buf_example: list[str] = []

    def _flush():
        nonlocal buf_meaning, buf_example
        example_joined = "".join(buf_example)
        cards.append([example_joined, buf_meaning or ""])
        buf_meaning, buf_example = None, []

    with pdfplumber.open(pdf_path) as pdf:
        for page in tqdm(pdf.pages, desc="进度", unit="页"):
            for table in page.extract_tables():
                # 若第一列是“序”，跳过表头
                start_idx = 1 if table and clean(table[0][0]) == "序" else 0
                for row in table[start_idx:]:
                    # 填充列数，确保至少有 5 列：序号/字/词性/词义/例句
                    row += [None] * (5 - len(row))
                    _, _, _, meaning_cell, example_cell = row[:5]

                    meaning = clean(meaning_cell)
                    example = clean(example_cell)
                    if not (meaning and example):
                        continue  # 词义或例句为空，跳过

                    if meaning:
                        buf_meaning, buf_example = meaning, []

                    if example:
                        buf_example.append(example)

                    combined_example = "".join(buf_example)
                    m = brk_pat.search(combined_example)
                    if m:
                        word = m.group(1)
                        if word not in word_tag_map:
                            seq = len(word_tag_map) + 1
                            word_tag_map[word] = f"{seq:03d}{word}"

                        _flush()

    pattern = re.compile(r"\[([^\]]+?)\]")
    for card in cards:
        example = card[0]
        index = example.find("[")
        word = example[index + 1]
        card[0] = pattern.sub(lambda m: HIGHLIGHT.format(m.group(1)), example)
        card.append(word_tag_map[word])

    return cards


if __name__ == "__main__":
    cards = parse_cards(PDF_PATH)
    with open("output.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(cards)
    print("over")
