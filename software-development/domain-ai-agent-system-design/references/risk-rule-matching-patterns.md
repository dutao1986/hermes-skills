# Risk Rule Matching Patterns

> How to map user input (disease names + assessment indicators) to domain risk IDs. Based on the 康养 sleep risk system with 40 risks (R001-R040).

### Pattern 0: Quick-Type Classification Mapping

When users directly select sleep issue types from a "快速分型" tab, each type maps to MULTIPLE candidate risks shown as a list for user confirmation.

```javascript
const TYPE_TO_RISK = {
  'sleepLatency': [
    { risk_id:'R001', name:'心理生理性入睡困难', desc:'上床后清醒时间延长，对睡眠结果过度关注' },
    { risk_id:'R002', name:'焦虑性沉思觉醒', desc:'睡前反复思考导致入睡困难' },
    { risk_id:'R011', name:'不宁腿综合征相关觉醒', desc:'静息状态下腿部不适感驱迫活动' },
    { risk_id:'R016', name:'疼痛相关觉醒', desc:'夜间疼痛加剧导致觉醒' },
  ],
  'nightWake': [
    { risk_id:'R004', name:'夜间频繁觉醒', desc:'夜间醒来次数≥3次，睡眠片段化' },
    { risk_id:'R005', name:'夜尿增多致觉醒', desc:'夜间起夜≥2次打断睡眠连续性' },
    { risk_id:'R008', name:'反流相关觉醒', desc:'胃内容物反流刺激致夜间觉醒' },
    { risk_id:'R009', name:'心源性夜醒', desc:'心脏疾病致夜间呼吸困难/胸痛觉醒' },
    { risk_id:'R010', name:'夜间低血糖相关觉醒', desc:'血糖波动致自主神经激活觉醒' },
  ],
  'earlyWake': [
    { risk_id:'R003', name:'清晨早醒', desc:'比预期起床时间早醒1小时以上，无法再入睡' },
    { risk_id:'R002', name:'焦虑性沉思觉醒', desc:'抑郁/焦虑导致早醒' },
  ],
  'snoring': [
    { risk_id:'R006', name:'睡眠呼吸暂停综合征', desc:'上气道塌陷致间歇低氧与微觉醒' },
    { risk_id:'R007', name:'呼吸相关睡眠障碍', desc:'COPD/哮喘夜间加重致低氧觉醒' },
  ],
  'rhythm': [
    { risk_id:'R014', name:'昼夜节律紊乱', desc:'睡眠-觉醒周期与昼夜不同步' },
    { risk_id:'R013', name:'卒中后睡眠障碍', desc:'脑损伤致觉醒调节障碍' },
  ],
};
```

**Auto-detect mixed type:** When user selects ≥2 distinct type categories, combine all unique risk IDs across selected types. Deduplicate by risk_id.

**User confirmation pattern:**
- **Single type:** Show all candidate risks with checkboxes, all pre-checked by default. User can uncheck non-applicable items. If none unchecked, all are used.
- **Multiple types:** Same combined deduplicated list, all pre-checked. User can remove any items.
- **No interaction needed:** Proceed with all matched risks as the default.

**UI pattern:** Grid of 5-6 type cards. After selection, render risk list inline below with checkboxes. Never auto-assign without showing the list — this educates the user about the risk taxonomy and prevents stale mappings from causing incorrect recommendations.

## Pattern 5: Medication-to-Risk Mapping

When users optionally select medications, map them to additional risks:

```javascript
const MED_TO_RISK = {
  '安眠药':  { risk_id:'R019', name:'安眠药依赖风险' },
  '利尿剂':  { risk_id:'R005', name:'夜尿增多致夜间觉醒风险' },
  '降糖药':  { risk_id:'R010', name:'夜间低血糖相关觉醒风险' },
  '降压药':  { risk_id:'R005', name:'夜尿增多致夜间觉醒风险' },
  '≥5种':    { risk_id:'R030', name:'多药联用风险' },
};
```

Methodology: medication selection is always optional (a UI section labeled "可选，增强风险评估准确性"). It adds hits to existing risk IDs, boosting their confidence/priority in the final sort.

## Pattern 1: Disease-Name-to-Risk Mapping

When a user selects diseases, map their names to risk IDs via a lookup dictionary.

```javascript
const DISEASE_TO_RISK = {
  '原发性高血压':       { risk_id:'R005', name:'夜尿增多致夜间觉醒风险' },
  '2型糖尿病':          { risk_id:'R010', name:'夜间低血糖相关觉醒风险' },
  '冠心病':             { risk_id:'R009', name:'心源性夜醒风险' },
  '心力衰竭':           { risk_id:'R009', name:'心源性夜醒风险' },
  '帕金森病':           { risk_id:'R015', name:'帕金森夜间运动症状风险' },
  '阿尔茨海默病':       { risk_id:'R014', name:'昼夜节律紊乱风险' },
  '慢性阻塞性肺疾病':   { risk_id:'R007', name:'呼吸相关睡眠障碍风险' },
  '阻塞性睡眠呼吸暂停': { risk_id:'R006', name:'睡眠呼吸暂停综合征风险' },
  '骨质疏松伴病理性骨折': { risk_id:'R036', name:'跌倒相关睡眠安全风险' },
  '失眠障碍':           { risk_id:'R001', name:'心理生理性入睡困难风险' },
  '前列腺增生':         { risk_id:'R005', name:'夜尿增多致夜间觉醒风险' },
  '胃食管反流病':       { risk_id:'R008', name:'反流相关觉醒风险' },
  '抑郁发作':           { risk_id:'R002', name:'焦虑性沉思觉醒风险' },
  '骨关节炎':           { risk_id:'R036', name:'跌倒相关睡眠安全风险' },
  '肥胖症':             { risk_id:'R006', name:'睡眠呼吸暂停综合征风险' },
};
```

**Deduplication rule:** When multiple diseases map to the same risk, only add it once. Use `risk_id` as the dedup key.

## Pattern 2: Indicator-to-Risk Mapping

When a user provides indicator selections (from the quick-assessment mode), map them to risks:

```javascript
const INDICATOR_TO_RISK = {
  sleepLatency: {
    '>60分钟': { risk_id:'R001', name:'心理生理性入睡困难风险', priority:'P0' },
  },
  nightWake: {
    '≥3次': { risk_id:'R004', name:'夜间频繁觉醒风险', priority:'P0' },
  },
  earlyWake: {
    '早2h+': { risk_id:'R003', name:'清晨早醒风险', priority:'P1' },
  },
  snoring: {
    '有打鼾':   { risk_id:'R006', name:'睡眠呼吸暂停综合征风险', priority:'P1' },
    '呼吸暂停': { risk_id:'R006', name:'睡眠呼吸暂停综合征风险', priority:'P0' },
  },
  daytime: {
    '嗜睡': { risk_id:'R012', name:'日间嗜睡风险', priority:'P0' },
  },
};
```

**Priority convention:**
- `P0` = high priority (display first, escalate)
- `P1` = medium priority
- `P2` = low priority (nice-to-know)

## Pattern 3: Free-Text Keyword Matching

When the user provides a free-text description alongside indicators, scan for keywords that trigger additional risks:

```javascript
const TEXT_RISK_TRIGGERS = [
  { keywords: ['入睡困难','睡不着','躺','翻来覆去'], risk_id:'R001' },
  { keywords: ['夜醒','醒过来','半夜','频繁醒'],      risk_id:'R004' },
  { keywords: ['早醒','凌晨','天没亮'],                 risk_id:'R003' },
  { keywords: ['打鼾','打呼噜','呼吸暂停','憋住'],       risk_id:'R006' },
  { keywords: ['白天困','嗜睡','坐着睡着'],             risk_id:'R012' },
  { keywords: ['心慌','心悸','胸闷','喘不上气'],        risk_id:'R009' },
  { keywords: ['腿','抽','动','不宁'],                  risk_id:'R011' },
  { keywords: ['疼','痛'],                              risk_id:'R016' },
  { keywords: ['怕','担心','焦虑','烦躁'],              risk_id:'R002' },
];
```

## Pattern 4: Questionnaire Score Mapping

When a questionnaire is completed, map its score to risk IDs:

```javascript
const SCORE_TO_RISK = {
  isi: {
    moderate: { min:15, max:21, risk_ids: ['R001','R002'] },
    severe:   { min:22, max:28, risk_ids: ['R001','R002','R019'] },
  },
  stop_bang: {
    high_risk: { threshold:3, risk_ids: ['R006'] },
  },
};
```

## Combining Multiple Sources

When generating the final risk list, merge results from all applicable sources and deduplicate:

```javascript
function collectRisks(diseaseNames, indicators, text, questionnaires) {
  const risks = new Map();

  // Source 1: Disease names
  diseaseNames.forEach(name => {
    const match = DISEASE_TO_RISK[name];
    if (match && !risks.has(match.risk_id)) {
      risks.set(match.risk_id, { ...match, source:'disease', priority:'P1' });
    }
  });

  // Source 2: Indicator selections
  Object.entries(indicators).forEach(([key, val]) => {
    const match = INDICATOR_TO_RISK[key]?.[val];
    if (match && !risks.has(match.risk_id)) {
      risks.set(match.risk_id, { ...match, source:'indicator' });
    }
  });

  // Source 3: Text keyword matching
  TEXT_RISK_TRIGGERS.forEach(rule => {
    if (rule.keywords.some(kw => text.includes(kw))) {
      if (!risks.has(rule.risk_id)) {
        risks.set(rule.risk_id, { risk_id:rule.risk_id, source:'text', priority:'P1' });
      }
    }
  });

  // Source 4: Questionnaire scores
  // (apply score-to-risk mappings against provided scores)

  // Sort by priority: P0 first, then P1, then P2
  return Array.from(risks.values())
    .sort((a, b) => a.priority?.localeCompare(b.priority));
}
```

## Displaying Risks in the UI

Sort risks by priority, then show each with its source tag:

```
P0 夜间低血糖相关觉醒风险     (疾病匹配)
P0 心理生理性入睡困难风险     (指标匹配)
P1 睡眠呼吸暂停综合征风险     (疾病匹配)
P1 跌倒相关睡眠安全风险       (疾病匹配)
```

- P0 items get a red priority badge
- P1 items get a yellow/amber badge
- Source tag tells the user WHY this risk was identified (transparency)
