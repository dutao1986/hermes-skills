# Evaluation Dataset Structure

## Golden Dataset Format

A well-structured evaluation dataset uses a flat JSON array of cases, each with:

```json
{
  "case_id": "D01",
  "input": "男，72岁，高血压病史10年，血压控制不稳定",
  "disease": "原发性高血压 ICD-10:I10",
  "domain": ["疾病库", "饮食库", "运动库"],
  "expected_contain": ["低盐饮食", "规律服药", "血压监测", "避免剧烈运动"]
}
```

### Fields
| Field | Purpose |
|-------|---------|
| `id` | Unique identifier like `D01`, `E12`, `S08` (prefix=domain, number=sequential) |
| `input` | The full prompt/case description to feed the model |
| `disease` | Medical condition for categorization |
| `domain` | Which knowledge bases are needed to answer (for coverage analysis) |
| `expected_contain` | Key points that a good answer MUST include (for judge reference) |

## Recommended Distribution (100 Cases)

| Domain | Count | ID Range | Prefix |
|--------|-------|----------|--------|
| 疾病类 (Disease) | 20 | D01-D20 | D |
| 运动类 (Exercise) | 20 | E01-E20 | E |
| 饮食类 (Diet) | 20 | F01-F20 | F |
| 睡眠类 (Sleep) | 20 | S01-S20 | S |
| 照护类 (Care) | 20 | C01-C20 | C |

## Extended Dataset (250 Cases Total)

| Part | Count | Description |
|------|-------|-------------|
| Single-domain | 100 | Basic cases, one domain each |
| Comprehensive | 100 | Cross-domain cases (age+disease+BMI+sleep → health plan) |
| Complex | 50 | Multi-morbidity + multi-medication → annual intervention plan |

## Saved Files (from this session)
- **Dataset**: `D:\ai_coding\demo\hermes-demo\golden_dataset_v1.json` (100 cases)
- **Evaluation script**: `D:\ai_coding\demo\hermes-demo\eval_final.py`
- **Results**: `D:\ai_coding\demo\hermes-demo\eval_results.json`
- **Report**: `D:\ai_coding\demo\hermes-demo\模型对比评测报告.html`
