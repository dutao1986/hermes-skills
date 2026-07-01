# Data-Filling Preview Format (Accepted Pattern)

This file captures the exact preview format the user approved for data-filling tasks involving multi-entry tables in existing documents.

## Approved Preview Format

```
行业: 康养
  模块: 数据库
  建设内容: 业务生产库（老人档案、健康监测、照护记录、膳食数据）+ 向量库（康养知识文档切片，支撑RAG检索）+ 时序库（生命体征、睡眠分期、运动轨迹等流式数据）+ 知识图谱库（7个领域图谱，67万+实体）
  当前进度: 知识图谱库已完成，业务库/时序库持续运营，向量库与RAG管线已上线
  未来目标时间点: 2027.10.30完成全量知识文档向量化与增量更新机制
  研发进度: 完成7个图谱、67万+实体、业务库与时序库、RAG管线对接

行业: 幼教
  模块: 数据库
  建设内容: ...
  当前进度: ...
  未来目标时间点: 2027.10.30完成XXX
  研发进度: ...
```

## Key Rules

1. **行业: XXX** is at column 0 (no indent)
2. **Other fields** are indented with 3 spaces under the 行业 line
3. **One blank line** between entry blocks
4. **未来目标时间点** always uses the format: `YYYY.MM.DD完成XXX` (specific action + target)
5. **研发进度** is concise — 1 line listing completed items, not paragraphs
6. Content in each field stays within ~200 chars max
