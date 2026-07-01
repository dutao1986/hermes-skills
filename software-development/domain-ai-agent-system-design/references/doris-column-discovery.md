# Doris/Database Column Discovery

## Problem

LLM 经常猜错数据库字段名，导致运行时 SQL 报错：

```
Column 'music_subcategory' cannot be resolved.
Column 'music_category' cannot be resolved.
```

实际字段名可能是 `music_type`。

## Solution

**不要从模型知识猜字段名。调 `DESC` 确认。**

```python
cursor.execute("DESC dim_ec_elder_sleep_music")
for r in cursor.fetchall():
    print(f"{r[0]:30s} {r[1]:20s}")
```

## 常见 Doris 字段名陷阱

| 你猜想的名 | 实际名 |
|-----------|--------|
| `music_subcategory` | `music_type` |
| `music_category` | `music_type` |
| `disease_category_code` | 可能就叫 `category_code` |

## 在日志中的体现

每次技能调用的 `DB` 级别日志会记录 SQL 和返回行数。如果某张表返回 0 行，先怀疑字段名写错了。
