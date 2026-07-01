# Python DB → JSON 序列化：datetime 处理

## 问题

Doris/MySQL 查询结果中的 `datetime` / `date` 字段无法直接 JSON 序列化：

```python
import json
# TypeError: Object of type datetime is not JSON serializable
```

## 解决方案

### 方案一：通用 `_safe` 函数（推荐）

对 `dict(r)` 的返回结果做一次清洗：

```python
def _safe(r):
    """确保datetime可JSON序列化"""
    if r is None:
        return None
    d = dict(r)
    for k, v in d.items():
        if hasattr(v, 'isoformat'):
            d[k] = v.isoformat()
    return d
```

注意 `hasattr(v, 'isoformat')` 比 `isinstance(v, datetime)` 更健壮——它不仅匹配 `datetime` 和 `date`，还匹配任何实现了 `isoformat` 方法的对象。

### 方案二：JSONEncoder 子类

```python
class SafeEncoder(json.JSONEncoder):
    def default(self, obj):
        if hasattr(obj, 'isoformat'):
            return obj.isoformat()
        return super().default(obj)

json.dumps(data, cls=SafeEncoder)
```

方案二适合统一序列化场景。方案一更适合技能函数中逐个清洗返回值。

## 什么时候用

任何从数据库查询后返回给前端或 LLM 调用链的 dict/JSON，只要表中有时间字段都需要处理。

## 常见踩坑

1. **`dict()` 默认包含 `create_time`/`update_time`** — Doris 维表大多有这两个字段，`SELECT *` 会带回 datetime 类型。指定列名可以避免，但手动维护列列表更麻烦。
2. **`_safe()` 递归陷阱** — 不要在 `_safe()` 内部调用自己：`d = _safe(r)` 会导致无限递归。应该用 `d = dict(r)`。
3. **`pymysql` vs `mysql-connector`** — 两者返回的 datetime 类型相同，该方案对两者都适用。
