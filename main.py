#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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
from printer import print_table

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

                    # ① 尝试在例句里找 [字]
                    m = brk_pat.search(example)
                    if not m:
                        continue  # 没有方括号标记时，无法确定关键字，跳过
                    word = m.group(1)

                    # ② 记录字典（若首次出现）
                    if word not in word_tag_map:
                        tag = f"{len(word_tag_map) + 1:03d}{word}"
                        word_tag_map[word] = tag

                    # ③ 生成 front —— 把首次 [字] 替换为红色字
                    # front = brk_pat.sub(HIGHLIGHT.format(word), example, count=1)

                    cards.append([example, meaning])

    for card in cards:
        example = card[0]
        index = example.find("[")
        word = example[index + 1]
        card.append(word_tag_map[word])

    return cards


if __name__ == "__main__":
    cards = parse_cards(PDF_PATH)
    print_table(cards)
