import polars as pl

PATTERN = r"\[([^\]]+?)\]"
HIGHLIGHT = r"<span style='color:green'>$1</span>"
# new = pattern.sub(lambda m: HIGHLIGHT.format(m.group(1)), old)


def en2cn(expr: pl.Expr) -> pl.Expr:
    replacements = {
        ",": "，",
        ".": "。",
        ":": "：",
        ";": "；",
        "?": "？",
        "!": "！",
        "(": "（",
        ")": "）",
        " ": "",
    }
    for en, cn in replacements.items():
        expr = expr.str.replace_all(en, cn, literal=True)
    return expr


df = pl.read_json("input.json")
(
    df.unpivot(index=[], on=df.columns, variable_name="key", value_name="value")
    .explode("value")
    .with_columns(
        [
            en2cn(pl.col("value").list.get(0))
            .str.replace_all(PATTERN, HIGHLIGHT)
            .alias("col0"),
            en2cn(pl.col("value").list.get(1)).alias("col1"),
        ]
    )
    .select(["col0", "col1", "key"])
    .sort("key")
    .write_csv("output.csv", include_header=False)
)
print("over")
