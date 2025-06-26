import polars as pl

PATTERN = r"\[([^\]]+?)\]"
HIGHLIGHT = r"<span style='color:red'>$1</span>"
# new = pattern.sub(lambda m: HIGHLIGHT.format(m.group(1)), old)

df = pl.read_json("input.json")
(
    df.unpivot(index=[], on=df.columns, variable_name="key", value_name="value")
    .explode("value")
    .with_columns(
        [
            pl.col("value").list.get(0).alias("col0"),
            pl.col("value").list.get(1).alias("col1"),
        ]
    )
    .with_columns(pl.col("col0").str.replace_all(PATTERN, HIGHLIGHT))
    .select(["key", "col0", "col1"])
    .sort("key")
    .write_csv("output.csv", include_header=False)
)
print("over")
