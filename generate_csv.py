import polars as pl

PATTERN = r"\[([^\]]+?)\]"
HIGHLIGHT = r"<span style='color:green'>$1</span>"
# new = pattern.sub(lambda m: HIGHLIGHT.format(m.group(1)), old)

df = pl.read_json("input.json")
(
    df.unpivot(index=[], on=df.columns, variable_name="key", value_name="value")
    .explode("value")
    .with_columns(
        [
            pl.col("value")
            .list.get(0)
            .str.replace_all(",", "，", literal=True)
            .str.replace_all(" ", "", literal=True)
            .str.replace_all("(", "（", literal=True)
            .str.replace_all(")", "）", literal=True)
            .str.replace_all(PATTERN, HIGHLIGHT)
            .alias("col0"),
            pl.col("value")
            .list.get(1)
            .str.replace_all(",", "，", literal=True)
            .str.replace_all(" ", "", literal=True)
            .str.replace_all("(", "（", literal=True)
            .str.replace_all(")", "）", literal=True)
            .alias("col1"),
        ]
    )
    .select(["col0", "col1", "key"])
    .sort("key")
    .write_csv("output.csv", include_header=False)
)
print("over")
