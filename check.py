#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path
from typing import Any, List

# ──────────────────────────────────────────────
KEY_RE = re.compile(r"^[0-9]{3}[\u4E00-\u9FFF]$")  # 3 位数字 + 1 个汉字
HAS_CJK_RE = re.compile(r"[\u4E00-\u9FFF]")  # 任意汉字
# ──────────────────────────────────────────────


def lint(data: Any) -> List[str]:
    """Return a list of human-readable error messages."""
    errors: List[str] = []

    # ── root object check ────────────────────────────────────────────────
    if not isinstance(data, dict):
        return ["$: root must be an object"]

    if not data:
        errors.append("$: object must contain at least one key")

    # ── iterate over key/value pairs ─────────────────────────────────────
    for key, val in data.items():
        path = f"$/{key}"

        # ── key check ────────────────────────────────────────────────────
        if not isinstance(key, str):
            errors.append(f"{path}: key is not a string")
            continue
        if not KEY_RE.fullmatch(key):
            errors.append(f"{path}: key must be 3 digits + 1 Chinese character")
            continue

        han_char = key[-1]  # 取键中的汉字
        han_escaped = re.escape(han_char)

        appear_once = rf"{han_escaped}"  # 至少一次 汉
        enclosed_once = rf"\[{han_escaped}\]"  # 至少一次 汉
        unenclosed_any = rf"(?<!\[){han_escaped}(?!\])"  # 裸奔 / 半裸

        # ── value (outer list) check ─────────────────────────────────────
        if not isinstance(val, list):
            errors.append(f"{path}: value must be a list")
            continue
        if not val:
            errors.append(f"{path}: list must contain at least one element")

        # ── inner pair checks ────────────────────────────────────────────
        for i, pair in enumerate(val):
            ppath = f"{path}[{i}]"

            # 类型与长度
            if not isinstance(pair, list):
                errors.append(f"{ppath}: expected list, got {type(pair).__name__}")
                continue
            if len(pair) != 2:
                errors.append(f"{ppath}: must have exactly 2 elements, got {len(pair)}")
                continue

            first, second = pair

            # ── 类型检查 ────────────────────────────────────────────────
            if not isinstance(first, str):
                errors.append(f"{ppath}[0]: must be string")
            if not isinstance(second, str):
                errors.append(f"{ppath}[1]: must be string")

            # ── 规则：first 必须出现 [汉]，且所有汉都被 [] 包裹 ──────────
            if isinstance(first, str):
                # ❶ 没出现任何 [汉]
                if not re.search(appear_once, first):
                    errors.append(f"{ppath}[0]: must contain the char '{han_char}'")
                # ❷ 出现了裸奔/半裸汉字
                if re.search(unenclosed_any, first):
                    errors.append(
                        f"{ppath}[0]: every '{han_char}' must be enclosed in '[' and ']'"
                    )

                # fucking!!!
                if not re.search(enclosed_once, first):
                    errors.append(f"{ppath}[0]: must contain the string '[{han_char}]'")

            # ── 规则：second 至少含一个汉字 ───────────────────────────
            if isinstance(second, str) and not HAS_CJK_RE.search(second):
                errors.append(
                    f"{ppath}[1]: must contain at least one Chinese character"
                )

    return errors


# ──────────────────────────────────────────────
def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python check.py <file.json>", file=sys.stderr)
        sys.exit(2)

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        sys.exit(2)

    try:
        with path.open(encoding="utf-8") as fp:
            data = json.load(fp)
    except json.JSONDecodeError as e:
        print(f"JSON syntax error: {e}", file=sys.stderr)
        sys.exit(1)

    problems = lint(data)
    if problems:
        print("✗ Found problems:")
        for msg in problems:
            print("  -", msg)
        sys.exit(1)

    print("✓ All good!")
    sys.exit(0)


if __name__ == "__main__":
    main()
