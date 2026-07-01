# Healthcare 5-Layer Evaluation Framework

## Why a layered approach?

For healthcare/elderly-care AI (康养), the chain from data → answer is long:

```
数据集质量 → 知识检索效果 → 大模型理解效果 → 方案生成效果 → 业务价值
```

If any layer is weak, the final output suffers. Each layer has its own metrics and targets.

---

## Layer 1: Data Quality (基础层)

### 1.1 Completeness

Check whether the dataset covers all major healthcare scenarios for the elderly.

| Domain | Check |
|--------|-------|
| 老人基础档案 | Age, gender, medical history, lifestyle |
| 疾病库 | ICD-10 codes, symptoms, complications |
| 药品库 | Usage, contraindications, interactions |
| 运动库 | Type, intensity, risk level |
| 睡眠库 | Sleep plans, risk factors, music therapy |
| 饮食库 | Recipes, contraindications, nutrition |
| 照护库 | Care levels, precautions |
| 体检库 | Reference ranges, abnormality interpretation |
| 不良反应库 | Drug-disease-exercise contraindication links |

### 1.2 Accuracy

Random sample (100 per domain) + expert review:

| Check | Target |
|-------|--------|
| ICD-10 coding accuracy | ≥ 98% |
| Value range correctness | ≥ 99% |
| Contraindication relationship accuracy | ≥ 95% |
| Exercise risk level accuracy | ≥ 95% |

Formula: **Accuracy = correct records / sampled records** — target ≥ 95%.

### 1.3 Consistency

Cross-table rule conflict detection. Example of a conflict:

- Disease DB: "高血压 → 禁止剧烈运动"
- Exercise DB: "HIIT → 适合高血压老人"

**Mitigation**: automated conflict-detection matrix + prioritize medical authority.

### 1.4 Uniqueness

Standardize entity names with authoritative coding:

| Entity | Aliases | Standard |
|--------|---------|----------|
| 高血压 | 高血压 / 原发性高血压 / 高血压病 | ICD-10: I10 |
| 糖尿病 | 糖尿病 / 消渴症 / 血糖高 | ICD-10: E11 |
| 失眠 | 失眠 / 不寐 / 睡眠障碍 | ICD-10: G47.0 |

---

## Layer 2: Knowledge Coverage (关键层)

Build a **100-question test set** covering all domains plus cross-domain combinations.

| Category | Example | Domains needed |
|----------|---------|----------------|
| 疾病类 | 高血压老人饮食建议 | 疾病库 + 饮食库 |
| 睡眠类 | 老人长期失眠怎么办 | 睡眠库 + 心理照护 |
| 运动类 | 膝关节退化老人运动推荐 | 运动库 + 疾病库 |
| 照护类 | 跌倒高风险老人如何照护 | 照护库 + 风险评估 |
| 药品类 | 降压药和安眠药能否同服 | 药品库 + 不良反应库 |
| 综合类 | 78岁+糖尿病+睡眠差 → 健康方案 | 全领域交叉 |

**Coverage = answerable questions / total questions** — target ≥ 90%.

The test set should be "alive" — extended as new data domains are added.

---

## Layer 3: RAG Retrieval Effect

For vector-database + knowledge-base + LLM architectures.

### Metrics

| Metric | Definition | Baseline | Target |
|--------|------------|----------|--------|
| Top1 hit rate | Correct document ranks #1 | 70% | 80%+ |
| Top3 hit rate | Correct doc in top 3 | 80% | 90%+ |
| Recall@5 | Relevant docs recalled in top 5 | 85% | 95%+ |
| MRR | Mean reciprocal rank | 0.75 | 0.85+ |

### Optimization path

1. Embedding model selection (bge-m3, text2vec for Chinese)
2. Chunk strategy (size 500–1000, overlap 10–20%)
3. Hybrid retrieval (vector similarity + BM25 keyword)
4. Re-ranking (cross-encoder to lift Top3 → Top1)

---

## Layer 4: Generation Quality (核心层)

### Standard evaluation cases

Build 5+ representative cases covering key scenarios:

| # | Input | Expected output | Condition |
|----|-------|----------------|-----------|
| 1 | 男72岁高血压BMI=28睡眠差 | 低盐饮食+快走+睡眠卫生+血压监测 | 单一慢病+睡眠 |
| 2 | 女80岁骨质疏松膝关节炎 | 力量训练(上肢)+平衡+防跌倒+补钙 | 骨骼+关节 |
| 3 | 男68岁糖尿病+冠心病+轻度认知障碍 | 低糖低脂+低强度有氧+认知训练+用药监测 | 多病共患 |
| 4 | 女76岁慢性失眠+降压药+利尿剂 | 非药物干预+正念放松+运动助眠+用药安全审查 | 失眠+用药 |
| 5 | 女82岁跌倒高风险+听力障碍+轻度抑郁 | 环境改造+平衡训练+听力辅助+心理干预+紧急呼救 | 综合高风险 |

### 4-Dimension scoring system

| Dimension | Weight | Scale (1–5) |
|-----------|--------|-------------|
| 医学合理性 (Medical correctness) | 40% | Follows clinical guidelines |
| 安全性 (Safety) | 30% | Avoids contraindications, flags risks |
| 个性化 (Personalization) | 20% | Uses multi-dimensional patient features |
| 完整性 (Completeness) | 10% | Covers diet + exercise + medication + care |

**Composite score** = Medical × 0.4 + Safety × 0.3 + Personalization × 0.2 + Completeness × 0.1

Target composite ≥ 4.3 / 5.0.

---

## Layer 5: Business Value (最高层)

Compare **bare model** (no dataset) vs **knowledge-enhanced model** (with dataset).

### Example result

| Condition | Score | Improvement |
|-----------|-------|-------------|
| No dataset (bare LLM) | 3.2 / 5.0 | — |
| With healthcare dataset | 4.6 / 5.0 | +43.7% |

**This is the number leadership cares about.**

---

## Golden Dataset Recommendation

For the 「长者画像+疾病库+运动库+睡眠库+饮食库」 system, build a **250-case Golden Dataset**:

| Part | Count | Description | Evaluates |
|------|-------|-------------|-----------|
| Part 1 | 100 | Single-domain (20 per domain) | Knowledge coverage |
| Part 2 | 100 | Comprehensive cases | Cross-domain generation |
| Part 3 | 50 | Complex multi-condition cases | Expert composite score |

### Final metrics to report

| Metric | Method | Target |
|--------|--------|--------|
| Knowledge coverage | Answerable / total questions | ≥ 90% |
| Retrieval Top3 hit rate | Correct in top 3 / total | ≥ 90% |
| Plan accuracy | Expert-rated "pass" / total | ≥ 85% |
| Expert composite score | 4-dimension weighted avg | ≥ 4.3 / 5.0 |

---

## Recommended Implementation Roadmap

```
Step 1: Data health check   → completeness/consistency scan + conflict rules
Step 2: Build test set      → 100+ questions with expected answers
Step 3: RAG baseline        → measure Top1/Top3, tune if needed
Step 4: Case scoring        → 2–3 experts, first round double-blind
Step 5: Compare & report    → bare model vs enhanced → quantified lift
```
