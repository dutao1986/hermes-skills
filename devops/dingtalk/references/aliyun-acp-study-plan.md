# Aliyun ACP Big Data Engineer - 60-Day Study Plan

Complete 60-day study schedule for Aliyun ACP Big Data Engineer certification exam. Designed for 10-minute daily pushes over 2 months.

## Exam Weight Distribution

- **First Tier** (40%): MaxCompute (offline) + Flink/Blink (streaming)
- **Second Tier** (25%): Hologres + Elasticsearch
- **Third Tier** (20%): DataWorks (development & governance)
- **Fourth Tier** (15%): Foundation concepts (Lambda/Kappa, PAI, data lake)

## 60-Day Topic Sequence

### Week 1: MaxCompute Foundations (Day 1-7)
```
Day 1:  MaxCompute SQL 基础语法
Day 2:  分区表设计与优化
Day 3:  窗口函数详解
Day 4:  复杂JOIN操作
Day 5:  UDF（用户自定义函数）
Day 6:  数据导入导出
Day 7:  MaxCompute 架构与权限
```

### Week 2: MaxCompute Advanced (Day 8-14)
```
Day 8:  数据倾斜（重点）
Day 9:  MapJoin 优化
Day 10: Group By 优化
Day 11: Cost 优化
Day 12: 生命周期管理
Day 13: SQL调优实战
Day 14: 第1-2周综合测试（5道模拟题）
```

### Week 3: Flink Stream Computing (Day 15-21)
```
Day 15: Flink 基础概念
Day 16: 时间语义（Event Time/Processing Time）
Day 17: Watermark 机制
Day 18: 窗口操作（时间窗口/计数窗口）
Day 19: 状态管理（StateBackend）
Day 20: Exactly-Once 语义
Day 21: Flink SQL 语法
```

### Week 4: Hologres Real-time DW (Day 22-28)
```
Day 22: Hologres 架构原理
Day 23: Hologres vs MaxCompute 区别
Day 24: 外部表加速查询
Day 25: Binlog 功能与实时写入
Day 26: Hologres 查询优化
Day 27: Hologres 与 Flink 集成
Day 28: 第3-4周综合测试（5道模拟题）
```

### Week 5: Elasticsearch (Day 29-35)
```
Day 29: ES 基础概念
Day 30: 倒排索引原理
Day 31: DSL 查询语法
Day 32: 聚合查询
Day 33: 集群架构（Master/Data节点）
Day 34: ES 性能优化
Day 35: 第5周测试（5道模拟题）
```

### Week 6: DataWorks (Day 36-42)
```
Day 36: DataWorks 基础与界面
Day 37: 调度依赖配置
Day 38: 参数赋值与变量
Day 39: 数据质量监控
Day 40: 数据地图与血缘分析
Day 41: 数据开发最佳实践
Day 42: 第6周测试（5道模拟题）
```

### Week 7: Data Governance & Comprehensive (Day 43-49)
```
Day 43: Lambda vs Kappa 架构
Day 44: PAI 机器学习基础
Day 45: 数据湖（OSS + Delta Lake/Iceberg）
Day 46: 数据安全与权限
Day 47: 大数据治理体系
Day 48: 成本优化策略
Day 49: 第7周测试（5道模拟题）
```

### Week 8: Final Review + Mock Exams (Day 50-60)
```
Day 50: 模拟题专项训练 - MaxCompute 篇（10题）
Day 51: 模拟题专项训练 - Flink 篇（10题）
Day 52: 模拟题专项训练 - Hologres 篇（10题）
Day 53: 模拟题专项训练 - ES 篇（10题）
Day 54: 模拟题专项训练 - DataWorks 篇（10题）
Day 55: 模拟题专项训练 - 综合篇（10题）
Day 56: 模拟题专项训练 - 跨平台集成（10题）
Day 57: 错题复盘（总结高频错题）
Day 58: 考前冲刺（高频考点速记）
Day 59: 模拟考试（完整套题，20题）
Day 60: 考前提醒+信心建立
```

## Key Exam Points by Tier

### First Tier (Must Know)
- **MaxCompute**: SQL window functions, complex JOIN, data skew (Long Tail), MapJoin hint, partition table design, UDF development, SQL tuning
- **Flink**: Event Time vs Processing Time, Watermark semantics, StateBackend, Exactly-Once guarantee, window operations

### Second Tier (High Frequency)
- **Hologres**: Row-store vs Column-store, external tables, Binlog, real-time write optimization
- **Elasticsearch**: Inverted index, DSL query syntax, cluster architecture (Master/Data roles)

### Third Tier (Practical)
- **DataWorks**: Scheduling dependencies, parameter assignment, data quality rules, lineage analysis

### Fourth Tier (Foundational)
- **Lambda vs Kappa architecture** differences
- **PAI** - basic workflow only (no algorithm derivation needed)
- **Data Lake** - OSS + Delta Lake/Iceberg concepts

## Cron Job Configuration Example

```bash
hermes cron create \
  --name "阿里云ACP备考每日推送" \
  --schedule "0 10 * * *" \
  --repeat 60 \
  --deliver local \
  --prompt "[Full prompt with 60-day topic list]"
```

Required keyword: "阿里云"
Webhook: Configured for each ACP study robot

## Success Metrics

- Daily completion rate target: >90%
- Weekly checkpoint pass rate target: >80%
- Final exam mock score target: >85%

This plan is battle-tested for passing the Aliyun ACP Big Data Engineer certification.